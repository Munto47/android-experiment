# Android Intent Communication Reference

## Intent types

### 1. Explicit Intent
Directly specifies the target component class. Used for in-app navigation.

```kotlin
// Simple navigation
val intent = Intent(this, SecondActivity::class.java)
startActivity(intent)
```

### 2. Explicit Intent with data
Pass data via putExtra() using key-value pairs.

```kotlin
// Sender
val intent = Intent(this, SecondActivity::class.java).apply {
    putExtra("user_name", "张三")
    putExtra("user_id", 12345)
    putExtra("is_admin", true)
}
startActivity(intent)

// Receiver (in SecondActivity.onCreate)
val userName = intent.getStringExtra("user_name") ?: "未知"
val userId = intent.getIntExtra("user_id", -1)
val isAdmin = intent.getBooleanExtra("is_admin", false)
```

### 3. Activity Result (startActivityForResult replacement)
Use registerForActivityResult — the AndroidX recommended API.

```kotlin
class SenderActivity : AppCompatActivity() {
    private val resultLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        when (result.resultCode) {
            RESULT_OK -> {
                val data = result.data?.getStringExtra("result_data")
                // Handle successful result
            }
            RESULT_CANCELED -> {
                // Handle cancellation
            }
        }
    }

    private fun launchForResult() {
        val intent = Intent(this, ReceiverActivity::class.java)
        resultLauncher.launch(intent)
    }
}

// Receiver returns data
class ReceiverActivity : AppCompatActivity() {
    private fun returnResult() {
        val intent = Intent().apply {
            putExtra("result_data", "Return value here")
        }
        setResult(RESULT_OK, intent)
        finish()
    }

    private fun cancelResult() {
        setResult(RESULT_CANCELED)
        finish()
    }
}
```

### 4. Implicit Intent
Describes an action without specifying the component. System finds matching apps.

```kotlin
// Open web page
val webIntent = Intent(Intent.ACTION_VIEW, Uri.parse("https://www.example.com"))
if (webIntent.resolveActivity(packageManager) != null) {
    startActivity(webIntent)
}

// Open dialer (doesn't require CALL_PHONE permission)
val dialIntent = Intent(Intent.ACTION_DIAL, Uri.parse("tel:10086"))
if (dialIntent.resolveActivity(packageManager) != null) {
    startActivity(dialIntent)
}

// Open SMS app
val smsIntent = Intent(Intent.ACTION_SENDTO, Uri.parse("smsto:10086")).apply {
    putExtra("sms_body", "预填充的短信内容")
}
if (smsIntent.resolveActivity(packageManager) != null) {
    startActivity(smsIntent)
}

// Send email
val emailIntent = Intent(Intent.ACTION_SENDTO).apply {
    data = Uri.parse("mailto:user@example.com")
    putExtra(Intent.EXTRA_SUBJECT, "邮件主题")
    putExtra(Intent.EXTRA_TEXT, "邮件正文")
}

// Share text
val shareIntent = Intent(Intent.ACTION_SEND).apply {
    type = "text/plain"
    putExtra(Intent.EXTRA_TEXT, "要分享的文字内容")
}
startActivity(Intent.createChooser(shareIntent, "分享到"))
```

## Key rules

1. **Always check resolveActivity()** before launching implicit intents:
   ```kotlin
   if (intent.resolveActivity(packageManager) != null) { startActivity(intent) }
   else { /* show error or fallback */ }
   ```

2. **Never use deprecated startActivityForResult()**. Always use
   `registerForActivityResult(ActivityResultContracts.StartActivityForResult())`.

3. **Add permissions to manifest** when needed:
   - `CALL_PHONE` for direct calling (ACTION_CALL)
   - `INTERNET` for web access indirectly
   - `SEND_SMS` for SMS (but ACTION_SENDTO doesn't need it — it just opens the app)

4. **Data types supported by putExtra**: String, Int, Long, Float, Double, Boolean,
   Serializable, Parcelable, Bundle, and arrays of these types.

5. **Activity registration**: All activities must be declared in AndroidManifest.xml.
   Only the launcher activity needs `exported="true"` with the MAIN/LAUNCHER
   intent filter.
