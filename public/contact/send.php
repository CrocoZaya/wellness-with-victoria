<?php
// Wellness With Victoria — contact form handler (same approach as Book of Memory).
// config.php (written at deploy time, not in git) may hold: ['turnstile_secret' => '...'].
declare(strict_types=1);

$TO   = 'idealglasscreations@gmail.com';
$FROM = 'noreply@wellnesswithvictoria.com';
$cfg  = is_file(__DIR__ . '/config.php') ? (include __DIR__ . '/config.php') : [];
$SECRET = (is_array($cfg) && !empty($cfg['turnstile_secret'])) ? $cfg['turnstile_secret'] : '1x0000000000000000000000000000000AA'; // Cloudflare test key

$lang = in_array($_POST['lang'] ?? '', ['en', 'ru', 'es'], true) ? $_POST['lang'] : 'en';
$json = strpos($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json') !== false;

function done(bool $ok, string $error = ''): void {
    global $json, $lang;
    if ($json) {
        header('Content-Type: application/json; charset=utf-8');
        if (!$ok) http_response_code($error === 'rate' ? 429 : 400);
        echo json_encode(['ok' => $ok, 'error' => $error]);
    } else {
        $base = $lang === 'en' ? '/' : '/' . $lang . '/';
        header('Location: ' . $base . 'contact/?contact=' . ($ok ? 'ok' : ($error ?: 'error')) . '#contact-form', true, 303);
    }
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { http_response_code(405); exit; }
if (!empty($_POST['website'])) done(true); // honeypot: pretend success

$name  = trim((string)($_POST['name'] ?? ''));
$email = trim((string)($_POST['email'] ?? ''));
$topic = trim((string)($_POST['topic'] ?? ''));
$msg   = trim((string)($_POST['message'] ?? ''));
if ($name === '' || mb_strlen($name) > 100 || preg_match('/[\r\n]/', $name)
    || !filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 200
    || mb_strlen($topic) > 60 || preg_match('/[\r\n]/', $topic)
    || mb_strlen($msg) < 2 || mb_strlen($msg) > 5000) done(false, 'invalid');

// Rate limit: 5 messages per hour per IP
$ip = $_SERVER['REMOTE_ADDR'] ?? '';
$rf = sys_get_temp_dir() . '/wwv_contact_' . md5($ip);
$hits = array_filter((array)@json_decode((string)@file_get_contents($rf), true), fn($t) => is_int($t) && $t > time() - 3600);
if (count($hits) >= 5) done(false, 'rate');

// Captcha (Cloudflare Turnstile)
$token = (string)($_POST['cf-turnstile-response'] ?? '');
if ($token === '') done(false, 'captcha');
$ctx = stream_context_create(['http' => [
    'method' => 'POST', 'timeout' => 10,
    'header' => 'Content-Type: application/x-www-form-urlencoded',
    'content' => http_build_query(['secret' => $SECRET, 'response' => $token, 'remoteip' => $ip]),
]]);
$res = @file_get_contents('https://challenges.cloudflare.com/turnstile/v0/siteverify', false, $ctx);
$v = $res ? json_decode($res, true) : null;
if (empty($v['success'])) done(false, 'captcha');

$subject = '=?UTF-8?B?' . base64_encode('Wellness With Victoria: ' . ($topic ?: 'message') . ' from ' . $name) . '?=';
$body = "Name: $name\nEmail: $email\nTopic: $topic\nPage language: $lang\n\n$msg\n\n-- \nSent from the contact form on wellnesswithvictoria.com";
$headers = implode("\r\n", [
    'From: =?UTF-8?B?' . base64_encode('Wellness With Victoria') . "?= <$FROM>",
    "Reply-To: $email",
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: base64',
]);
if (!mail($TO, $subject, chunk_split(base64_encode($body)), $headers, '-f' . $FROM)) done(false, 'send');

$hits[] = time();
@file_put_contents($rf, json_encode(array_values($hits)));
done(true);
