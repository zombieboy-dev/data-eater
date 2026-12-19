"""Run after `npx cap add android`.
1) keeps the screen on while the app is open (the tool must stay in the foreground)
2) declares the VIBRATE permission so navigator.vibrate() works inside the WebView
Every step is best-effort: if a file is not where expected the build still goes on."""
import glob, re, sys

# 1) MainActivity: FLAG_KEEP_SCREEN_ON
files = glob.glob("android/app/src/main/java/**/MainActivity.java", recursive=True)
if files:
    p = files[0]
    s = open(p, encoding="utf-8").read()
    if "FLAG_KEEP_SCREEN_ON" not in s:
        pkg = re.search(r"^package\s+[^;]+;", s, re.M).group(0)
        open(p, "w", encoding="utf-8").write(pkg + """

import android.os.Bundle;
import android.view.WindowManager;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }
}
""")
        print("patched", p)
else:
    print("WARNING: MainActivity.java not found - screen-on patch skipped")

# 2) AndroidManifest: VIBRATE
m = "android/app/src/main/AndroidManifest.xml"
try:
    s = open(m, encoding="utf-8").read()
    if "android.permission.VIBRATE" not in s:
        perm = '<uses-permission android:name="android.permission.VIBRATE" />'
        if "</manifest>" in s:
            s = s.replace("</manifest>", "    " + perm + "\n</manifest>")
            open(m, "w", encoding="utf-8").write(s)
            print("added VIBRATE permission")
except FileNotFoundError:
    print("WARNING: AndroidManifest.xml not found - vibrate permission skipped")
sys.exit(0)
