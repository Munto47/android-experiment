# Android Activity Lifecycle Reference

## Lifecycle states and callbacks

The Activity lifecycle has 7 key callbacks that define how an Activity behaves
as it becomes visible, gains focus, loses focus, and is destroyed.

### Callback order diagrams

**Normal startup (first launch):**
```
onCreate() -> onStart() -> onResume()  [Activity running]
```

**Navigating to another Activity:**
```
onPause() -> onStop()  [Activity stopped, in background]
```

**Returning from background (user presses Back):**
```
onRestart() -> onStart() -> onResume()  [Activity running again]
```

**Activity destroyed:**
```
onPause() -> onStop() -> onDestroy()  [Activity gone]
```

### Callback descriptions

| Callback | When called | What to do |
|----------|------------|------------|
| `onCreate()` | Activity first created | Inflate layout, init views, set up adapters. Called once per lifecycle. |
| `onStart()` | Activity becoming visible | Activity visible but not interactable yet. Brief state. |
| `onResume()` | Activity in foreground | Start animations, sensors, location updates. Activity is now interactable. |
| `onPause()` | Activity losing focus | Save persistent data, stop animations, release camera. Must be fast — next Activity won't start until this returns. |
| `onStop()` | Activity no longer visible | Release heavy resources, unregister receivers. Activity may be killed if memory needed. |
| `onRestart()` | Returning from stopped state | Called between onStop and onStart. Restore state if needed. |
| `onDestroy()` | Activity being destroyed | Final cleanup. Called after finish() or configuration change. Not guaranteed to be called. |

### Demonstration Activity pattern

```kotlin
class LifecycleActivity : AppCompatActivity() {
    private val logBuilder = StringBuilder()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_lifecycle)
        addLog("onCreate() - Activity created")
        updateLogView()
    }

    override fun onStart() {
        super.onStart()
        addLog("onStart() - Activity becoming visible")
        updateLogView()
    }

    override fun onResume() {
        super.onResume()
        addLog("onResume() - Activity in foreground (interactable)")
        updateLogView()
    }

    override fun onPause() {
        super.onPause()
        addLog("onPause() - Activity losing focus")
        updateLogView()
    }

    override fun onStop() {
        super.onStop()
        addLog("onStop() - Activity no longer visible")
        updateLogView()
    }

    override fun onRestart() {
        super.onRestart()
        addLog("onRestart() - Activity restarting from stopped")
        updateLogView()
    }

    override fun onDestroy() {
        super.onDestroy()
        addLog("onDestroy() - Activity being destroyed")
    }

    private fun addLog(event: String) {
        val time = SimpleDateFormat("HH:mm:ss.SSS", Locale.getDefault()).format(Date())
        logBuilder.append("[$time] $event\n")
    }

    private fun updateLogView() {
        findViewById<TextView>(R.id.tv_log).text = logBuilder.toString()
    }
}
```

### Triggering lifecycle transitions

- **Start another Activity** -> triggers onPause, then onStop on current Activity
- **Press Back** -> returns to previous Activity, triggers onRestart, onStart, onResume
- **Press Home** -> triggers onPause, then onStop
- **Call finish()** -> triggers onPause, onStop, onDestroy
- **Rotate screen** -> triggers full destroy/recreate cycle (unless configChanges handled)
- **Receive phone call** -> triggers onPause

### Logcat monitoring

To verify lifecycle behavior:
```bash
adb logcat -s LifecycleActivity:V MainActivity:V
```

Or filter in logcat:
```bash
adb logcat | grep -E "LifecycleActivity|MainActivity"
```
