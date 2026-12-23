import os, re, subprocess, time
import xml.etree.ElementTree as ET

PKG = 'com.example.offline_posts_app'
OUT = 'screenshots'
os.makedirs(OUT, exist_ok=True)
log = open(f'{OUT}/run_log.txt', 'w')

def say(*a):
    print(*a, flush=True); print(*a, file=log, flush=True)

def adb(*a):
    r = subprocess.run(['adb', *a], capture_output=True, timeout=120)
    return r.stdout

def sh(cmd):
    return adb('shell', cmd).decode(errors='replace')

W, H = map(int, re.findall(r'(\d+)x(\d+)', sh('wm size'))[-1])

def nodes():
    for _ in range(6):
        sh('uiautomator dump /sdcard/u.xml')
        t = adb('exec-out', 'cat', '/sdcard/u.xml').decode(errors='replace')
        try:
            res = []
            for n in ET.fromstring(t[t.index('<?xml'):].strip()).iter('node'):
                b = list(map(int, re.findall(r'\d+', n.get('bounds'))))
                res.append((b, n.get('clickable') == 'true',
                            (n.get('content-desc') or '') + (n.get('text') or '')))
            return res
        except Exception as e:
            say('dump retry', repr(e)); time.sleep(3)
    return []

def texts():
    return [t for _, _, t in nodes() if t]

def wait(word, secs=120):
    end = time.time() + secs
    while time.time() < end:
        ts = texts()
        if any(word in t for t in ts):
            time.sleep(2); return ts
        time.sleep(3)
    say('NOT FOUND', word, ts); raise SystemExit(f'not found: {word}')

def right_buttons():
    r = sorted(b for b, c, _ in nodes() if c and b[0] > W * .75)
    return sorted(r, key=lambda b: b[1])

def tap(b):
    sh(f'input tap {(b[0]+b[2])//2} {(b[1]+b[3])//2}')
    time.sleep(3)

def shot(name):
    with open(f'{OUT}/{name}.png', 'wb') as f:
        f.write(adb('exec-out', 'screencap', '-p'))
    say('shot', name, '|', [t[:40] for t in texts()][:12])

def start():
    sh(f'am start -n {PKG}/.MainActivity'); 

def flutter_log():
    return adb('logcat', '-d', '-s', 'flutter').decode(errors='replace')

say(adb('install', '-r', '/tmp/app/build/app/outputs/flutter-apk/app-debug.apk').decode())
FIRST = 'sunt aut facere'   # title of post 1 in the API
adb('logcat', '-c')
start(); wait(FIRST); shot('1_posts')

tap(right_buttons()[0]); wait('No favorites yet'); shot('4_empty')
sh('input keyevent 4'); wait(FIRST)

stars = right_buttons()[1:4]
say('stars', stars)
for b in stars: tap(b)
shot('2_favorite_star')
tap(right_buttons()[0]); wait(FIRST); shot('3_favorites')
say(flutter_log())

sh(f'am force-stop {PKG}')
say('airplane', sh('cmd connectivity airplane-mode enable'), sh('settings get global airplane_mode_on'))
time.sleep(8)
adb('logcat', '-c')
start(); wait(FIRST); shot('5_offline_posts')
tap(right_buttons()[0]); wait(FIRST); shot('6_offline_favorites')
say(flutter_log())
say('ALL DONE')
