import subprocess,time,re,sys,os,html
api=sys.argv[1];out=f'results/{api}';os.makedirs(out,exist_ok=True);log=open(out+'/log.txt','w')
def sh(c,t=120):
    try:r=subprocess.run(c,shell=True,capture_output=True,text=True,timeout=t);o=r.stdout+r.stderr
    except subprocess.TimeoutExpired:o='TIMEOUT'
    return o.strip()
def say(*a):print(*a,flush=True);print(*a,file=log,flush=True)
def shot(n):os.system(f'adb exec-out screencap -p > {out}/{n}.png')
say('sdk',sh('adb shell getprop ro.build.version.release'),'webview',sh("adb shell dumpsys webviewupdate | grep -i 'current webview'"))
say('old 1.5:',sh('adb install test/old.apk',300));say('upgrade 1.6:',sh('adb install -r test/Hooshamooz.apk',300));say('remove:',sh('adb uninstall ir.saeid.hooshamooz'));say('fresh 1.6:',sh('adb install test/Hooshamooz.apk',300))
say('pm install:',sh('adb push test/Hooshamooz.apk /data/local/tmp/h.apk && adb shell pm install -r /data/local/tmp/h.apk',300))
sh('adb shell settings put global hide_error_dialogs 1');time.sleep(20);sh('adb logcat -c');say('start:',sh('adb shell am start -W -n ir.saeid.hooshamooz/com.javid.hooshamooz.MainActivity'))
time.sleep(25)
if not sh('adb shell pidof ir.saeid.hooshamooz'):say('restart',sh('adb shell am start -W -n ir.saeid.hooshamooz/com.javid.hooshamooz.MainActivity'));time.sleep(20)
shot('1-home')
def nodes():
    sh('adb shell uiautomator dump /sdcard/u.xml',60);x=sh('adb shell cat /sdcard/u.xml')
    r=[]
    for m in re.findall(r'<node ([^>]*)>',x):
        g=lambda k:(re.search(k+r'="([^"]*)"',m) or [0,''])[1]
        r.append((html.unescape(g('text') or g('content-desc')),list(map(int,re.findall(r'\d+',g('bounds'))))))
    return r
H=int(re.findall(r'(\d+)$',sh('adb shell wm size').split('x')[-1])[0])
def tap(t,exact=True,lo=.03,hi=1):
    for _ in range(14):
        N=nodes()
        for n,(a,b,c,d) in N:
            if n=='Wait':sh(f'adb shell input tap {(a+c)//2} {(b+d)//2}');time.sleep(3);break
        for n,(a,b,c,d) in N:
            if lo*H<(b+d)/2<hi*H and (n.strip()==t if exact else t in n) and d-b>8:
                sh(f'adb shell input tap {(a+c)//2} {(b+d)//2}');time.sleep(3);say('tapped',t);return True
        sh('adb shell input swipe 200 1100 200 750 500');time.sleep(1)
    say('NOT FOUND',t,[n for n,_ in nodes()][:40]);return False
tap('تمرین آزاد');shot('2-practice');tap('پایتون',False,.1,.8);time.sleep(2);shot('3-python')
if tap('اجرا',True,.15,.75):
    shot('4-run');time.sleep(30);shot('5-done');say('texts:',[n for n,_ in nodes() if n][:60])
say('running:',sh('adb shell pidof ir.saeid.hooshamooz'))
say('log:',sh("adb logcat -d | grep -iE 'hooshamooz|chromium|AndroidRuntime|FATAL' | grep -v -E 'AccessibilityNode|RuntimeInit|uiautomator|Shutting' | cut -c1-300 | tail -40"))
