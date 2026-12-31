import subprocess,time,re,sys,os,html
api=sys.argv[1];out=f'results/{api}';os.makedirs(out,exist_ok=True);log=open(out+'/log.txt','w')
def sh(c,t=120):
    try:r=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=t);o=r.stdout+r.stderr
    except subprocess.TimeoutExpired:o='TIMEOUT'
    return o.strip()
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
def shot(n):os.system(f'adb exec-out screencap -p > {out}/{n}.png')
say('sdk',sh('adb shell getprop ro.build.version.release'),'webview',sh("adb shell dumpsys webviewupdate | grep -i 'current webview'"))
say('install:',sh('adb install -r test/Hooshamooz.apk',300))
say('pm install:',sh('adb push test/Hooshamooz.apk /data/local/tmp/h.apk && adb shell pm install -r /data/local/tmp/h.apk',300))
sh('adb logcat -c');say('start:',sh('adb shell am start -W -n com.javid.hooshamooz/.MainActivity'))
time.sleep(25);shot('1-home')
def nodes():
    sh('adb shell uiautomator dump /sdcard/u.xml',60);x=sh('adb shell cat /sdcard/u.xml')
    r=[]
    for m in re.findall(r'<node ([^>]*)>',x):
        g=lambda k:(re.search(k+r'="([^"]*)"',m) or [0,''])[1]
        r.append((html.unescape(g('text') or g('content-desc')),list(map(int,re.findall(r'\d+',g('bounds'))))))
    return r
def tap(t,exact=True):
    for _ in range(8):
        for n,(a,b,c,d) in nodes():
            if (n.strip()==t if exact else t in n) and d-b>8:
                sh(f'adb shell input tap {(a+c)//2} {(b+d)//2}');time.sleep(3);say('tapped',t);return True
        sh('adb shell input swipe 200 900 200 500 400');time.sleep(1)
    say('NOT FOUND',t,[n for n,_ in nodes()][:40]);return False
tap('تمرین آزاد');shot('2-practice');tap('پایتون',False);time.sleep(2);shot('3-python')
if tap('اجرا'):
    time.sleep(30);shot('4-run');say('texts:',[n for n,_ in nodes() if n][:60])
say('running:',sh('adb shell pidof com.javid.hooshamooz'))
say('log:',sh("adb logcat -d | grep -iE 'hooshamooz|chromium|AndroidRuntime|FATAL' | tail -60"))
