<?php
// Website editor: changes made in the admin panel are written straight into the static pages,
// kept in data/admin/edits.json, and put back automatically after the site files are updated.
function ed_root() { return dirname(__DIR__); }
function ed_base() { static $b = null; if ($b === null) { $j = json_decode((string)@file_get_contents(__DIR__ . '/edit_base.json'), true); $b = is_array($j) ? $j : array('build' => '', 'pages' => array()); } return $b; }
function ed_file($path) { return ed_root() . $path . 'index.html'; }
function ed_edits() { $f = ed_root() . '/data/admin/edits.json'; $j = is_file($f) ? json_decode(file_get_contents($f), true) : null; return is_array($j) ? $j + array('pages' => array(), 'log' => array(), 'applied' => '') : array('pages' => array(), 'log' => array(), 'applied' => ''); }
function ed_url_ok($u) { return is_string($u) && strlen($u) <= 500 && preg_match('~^(https://|http://|mailto:|tel:|/|#)[^\s<>"\'\\\\]*$~', $u); }
function ed_esc($s) { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }

// Keep only simple inline formatting. Everything else is dropped, so nothing typed in the editor can run as code.
function ed_clean_html($html) {
  $html = (string)$html; if (strlen($html) > 6000) $html = substr($html, 0, 6000);
  $html = preg_replace('/<!--[\s\S]*?(-->|$)/', '', $html);
  $html = preg_replace('~<(script|style|iframe|object|embed|svg|template)\b[\s\S]*?(</\1>|$)~i', '', $html);
  $html = preg_replace('~</(div|p)>\s*<(div|p)\b[^>]*>~i', '<br>', $html);
  $html = str_replace(array('&nbsp;', "\xC2\xA0"), ' ', $html);
  $allowed = array('strong', 'b', 'em', 'i', 'br', 'a', 'span', 'small', 'sup', 'sub'); $out = ''; $open = array();
  foreach (preg_split('/(<[^>]*>)/', $html, -1, PREG_SPLIT_DELIM_CAPTURE) as $part) {
    if ($part === '') continue;
    if ($part[0] !== '<') { $out .= str_replace(array('<', '>'), array('&lt;', '&gt;'), $part); continue; }
    if (!preg_match('~^<(/?)([a-zA-Z0-9]+)\b([^>]*)>$~', $part, $m)) continue;
    $tag = strtolower($m[2]); if (!in_array($tag, $allowed, true)) continue;
    if ($m[1] === '/') { $k = array_search($tag, array_reverse($open, true), true); if ($k === false) continue; while (count($open) > $k) $out .= '</' . array_pop($open) . '>'; continue; }
    if ($tag === 'br') { $out .= '<br>'; continue; }
    $attr = '';
    if (preg_match('/\sclass\s*=\s*"([A-Za-z0-9 _\-]{1,80})"/', $m[3], $c)) $attr .= ' class="' . $c[1] . '"';
    if ($tag === 'a') { if (!preg_match('/\shref\s*=\s*"([^"]{1,500})"/', $m[3], $h) || !preg_match('~^(https://|http://|mailto:|tel:|/|#)[^\s<>"\'\\\\]*$~', html_entity_decode($h[1]))) continue; $attr .= ' href="' . ed_esc(html_entity_decode($h[1])) . '"'; }
    $out .= '<' . $tag . $attr . '>'; $open[] = $tag;
  }
  while ($open) $out .= '</' . array_pop($open) . '>';
  return trim(preg_replace('/[ \t\r\n]+/', ' ', $out));
}
// Write one page with the given overrides on top of whatever the file holds now.
function ed_apply($path, $o) {
  $base = ed_base(); if (!isset($base['pages'][$path])) return false; $bp = $base['pages'][$path];
  $f = ed_file($path); $html = @file_get_contents($f); if ($html === false) return false;
  foreach ($bp['text'] as $k => $orig) { $v = isset($o['text'][$k]) ? $o['text'][$k] : $orig; $html = preg_replace_callback('/<!--e:' . $k . '-->[\s\S]*?<!--\/e:' . $k . '-->/', function() use ($k, $v) { return '<!--e:' . $k . '-->' . $v . '<!--/e:' . $k . '-->'; }, $html, 1); }
  foreach ($bp['text'] as $k => $orig) {
    // hidden on/off
    $hide = !empty($o['hidden'][$k]); $html = preg_replace('/\sdata-e="' . $k . '"(?: hidden)?/', ' data-e="' . $k . '"' . ($hide ? ' hidden' : ''), $html, 1);
    // blocks the owner added under this one
    $html = preg_replace('/<!--x:' . $k . '-->[\s\S]*?<!--\/x:' . $k . '-->/', '', $html, 1);
    if (!empty($o['extra'][$k])) {
      $add = '<!--x:' . $k . '-->'; foreach ($o['extra'][$k] as $x) { $t = in_array($x['tag'], array('p', 'h2', 'h3', 'li'), true) ? $x['tag'] : 'p'; $add .= '<' . $t . ' data-x="' . $k . ':' . preg_replace('/[^a-f0-9]/', '', $x['id']) . '">' . $x['html'] . '</' . $t . '>'; } $add .= '<!--/x:' . $k . '-->';
      $html = preg_replace_callback('/<!--\/e:' . $k . '--><\/[a-z0-9]+>/', function($m) use ($add) { return $m[0] . $add; }, $html, 1);
    }
    // button / link target
    if (isset($bp['link'][$k])) { $href = isset($o['href'][$k]) ? $o['href'][$k] : $bp['link'][$k];
      $html = preg_replace_callback('/<a\b[^>]*\sdata-e="' . $k . '"[^>]*>/', function($m) use ($href) { return preg_replace_callback('/\shref="[^"]*"/', function() use ($href) { return ' href="' . ed_esc($href) . '"'; }, $m[0], 1); }, $html, 1); }
  }
  foreach ($bp['img'] as $k => $orig) {
    $v = isset($o['img'][$k]) ? $o['img'][$k] + $orig : null;
    $html = preg_replace_callback('/<img\b[^>]*\sdata-ei="' . $k . '"[^>]*>/', function($m) use ($v, $orig) {
      $t = $m[0]; $set = function($t, $name, $val) { return preg_match('/\s' . $name . '="[^"]*"/', $t) ? preg_replace_callback('/\s' . $name . '="[^"]*"/', function() use ($name, $val) { return ' ' . $name . '="' . ed_esc($val) . '"'; }, $t, 1) : $t; };
      $x = $v ? $v : $orig; $t = $set($t, 'alt', $x['alt']);
      if ($v && $v['src'] !== $orig['src']) { $t = preg_replace('/\s(?:data-)?srcset="[^"]*"/', '', $t); $t = $set($t, 'src', $v['src']); $t = $set($t, 'data-src', $v['src']); $t = $set($t, 'width', $v['w']); $t = $set($t, 'height', $v['h']); }
      return $t;
    }, $html, 1);
  }
  $title = isset($o['title']) ? $o['title'] : $bp['title']; $desc = isset($o['desc']) ? $o['desc'] : $bp['desc'];
  $html = preg_replace_callback('~<title>[\s\S]*?</title>~', function() use ($title) { return '<title>' . ed_esc($title) . '</title>'; }, $html, 1);
  foreach (array('name="description"' => $desc, 'property="og:title"' => $title, 'property="og:description"' => $desc, 'name="twitter:title"' => $title, 'name="twitter:description"' => $desc) as $sel => $val)
    $html = preg_replace_callback('~(<meta ' . preg_quote($sel, '~') . ' content=")[^"]*(")~', function($m) use ($val) { return $m[1] . ed_esc($val) . $m[2]; }, $html, 1);
  if ($html === null || strlen($html) < 500 || strpos($html, '</html>') === false) return false;
  $tmp = $f . '.tmp' . bin2hex(random_bytes(3)); if (@file_put_contents($tmp, $html, LOCK_EX) === false) return false;
  return @rename($tmp, $f);
}
// After the site files are replaced by an update, put every saved change back. Cheap when nothing changed.
function ed_sync() {
  $base = ed_base(); $f = ed_root() . '/data/admin/edits.json'; if (!$base['build'] || !is_file($f)) return;
  $e = ed_edits(); if ($e['applied'] === $base['build']) return;
  $h = @fopen($f, 'c+'); if (!$h) return; if (!flock($h, LOCK_EX | LOCK_NB)) { fclose($h); return; }
  $e = json_decode(stream_get_contents($h), true); if (!is_array($e)) $e = array(); $e += array('pages' => array(), 'log' => array(), 'applied' => '');
  if ($e['applied'] !== $base['build']) { foreach ($e['pages'] as $path => $o) ed_apply($path, $o); $e['applied'] = $base['build']; ftruncate($h, 0); rewind($h); fwrite($h, json_encode($e, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE)); }
  flock($h, LOCK_UN); fclose($h);
}
// Store an uploaded picture as a clean re-encoded copy. Returns array(src, w, h) or an error string.
function ed_store_image($file) {
  if (!isset($file['tmp_name']) || !is_uploaded_file($file['tmp_name']) || $file['error'] !== UPLOAD_ERR_OK) return 'The picture did not upload. Try again.';
  if ($file['size'] > 12 * 1024 * 1024) return 'The picture is larger than 12 MB.';
  $info = @getimagesize($file['tmp_name']); if (!$info || !in_array($info[2], array(IMAGETYPE_JPEG, IMAGETYPE_PNG, IMAGETYPE_WEBP), true)) return 'Use a JPG, PNG or WebP picture.';
  if ($info[0] < 200 || $info[1] < 200 || $info[0] * $info[1] > 60000000) return 'The picture must be at least 200 pixels wide and tall, and not gigantic.';
  if (!function_exists('imagecreatefromstring')) return 'This server cannot process pictures (GD is missing).';
  $im = @imagecreatefromstring(file_get_contents($file['tmp_name'])); if (!$im) return 'The picture could not be read.';
  if ($info[2] === IMAGETYPE_JPEG && function_exists('exif_read_data')) { $ex = @exif_read_data($file['tmp_name']); $o = isset($ex['Orientation']) ? (int)$ex['Orientation'] : 1; $deg = $o === 3 ? 180 : ($o === 6 ? -90 : ($o === 8 ? 90 : 0)); if ($deg) { $r = imagerotate($im, $deg, 0); if ($r) $im = $r; } }
  $w = imagesx($im); $hgt = imagesy($im); $max = 1600;
  if ($w > $max) { $nh = (int)round($hgt * $max / $w); $n = imagecreatetruecolor($max, $nh); imagealphablending($n, false); imagesavealpha($n, true); imagecopyresampled($n, $im, 0, 0, 0, 0, $max, $nh, $w, $hgt); $im = $n; $w = $max; $hgt = $nh; }
  else { imagepalettetotruecolor($im); imagesavealpha($im, true); }
  $dir = ed_root() . '/img/u'; if (!is_dir($dir)) @mkdir($dir, 0755, true); $name = bin2hex(random_bytes(8));
  if (function_exists('imagewebp') && @imagewebp($im, "$dir/$name.webp", 82)) return array('src' => "/img/u/$name.webp", 'w' => (string)$w, 'h' => (string)$hgt);
  if (@imagejpeg($im, "$dir/$name.jpg", 84)) return array('src' => "/img/u/$name.jpg", 'w' => (string)$w, 'h' => (string)$hgt);
  return 'The picture could not be saved.';
}
