# Android UI Components Reference

## Common widgets and their usage

### TextView — Display text
```xml
<TextView
    android:id="@+id/tv_display"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:text="Hello World"
    android:textSize="16sp"
    android:textColor="#333333" />
```
```kotlin
val tv = findViewById<TextView>(R.id.tv_display)
tv.text = "新的文字内容"
```

### EditText — Text input
```xml
<EditText
    android:id="@+id/et_input"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:hint="请输入内容..."
    android:inputType="text" />
```
```kotlin
val et = findViewById<EditText>(R.id.et_input)
val text = et.text.toString()
```

### Button — Click action
```xml
<Button
    android:id="@+id/btn_action"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:text="点击" />
```
```kotlin
findViewById<Button>(R.id.btn_action).setOnClickListener {
    // Handle click
}
```

### ImageView — Display images
```xml
<ImageView
    android:id="@+id/iv_photo"
    android:layout_width="100dp"
    android:layout_height="100dp"
    android:src="@android:drawable/ic_menu_gallery"
    android:contentDescription="示例图片" />
```

### CheckBox — Multi-select
```xml
<CheckBox android:id="@+id/cb_option1"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:text="选项1" />
```
```kotlin
val cb1 = findViewById<CheckBox>(R.id.cb_option1)
val selected = mutableListOf<String>()
if (cb1.isChecked) selected.add("选项1")
```

### RadioGroup / RadioButton — Single select
```xml
<RadioGroup android:id="@+id/rg_group"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="horizontal">
    <RadioButton android:id="@+id/rb_a" android:text="A" />
    <RadioButton android:id="@+id/rb_b" android:text="B" />
</RadioGroup>
```
```kotlin
val rg = findViewById<RadioGroup>(R.id.rg_group)
rg.setOnCheckedChangeListener { _, checkedId ->
    val rb = findViewById<RadioButton>(checkedId)
    // Handle selection: rb.text
}
```

### ToggleButton — Toggle state
```xml
<ToggleButton android:id="@+id/tb_wifi"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:textOn="ON" android:textOff="OFF" />
```
```kotlin
findViewById<ToggleButton>(R.id.tb_wifi)
    .setOnCheckedChangeListener { _, isChecked ->
        Toast.makeText(this, if (isChecked) "ON" else "OFF", Toast.LENGTH_SHORT).show()
    }
```

### Switch — Material toggle
```xml
<Switch android:id="@+id/sw_bluetooth"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:text="蓝牙" />
```
Same listener pattern as ToggleButton.

### SeekBar — Slider
```xml
<SeekBar android:id="@+id/sb_volume"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:max="100" android:progress="50" />
```
```kotlin
sb.setOnSeekBarChangeListener(object : SeekBar.OnSeekBarChangeListener {
    override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) {
        tvValue.text = "当前值: $progress"
    }
    override fun onStartTrackingTouch(seekBar: SeekBar?) {}
    override fun onStopTrackingTouch(seekBar: SeekBar?) {}
})
```

### ProgressBar — Progress indicator
```xml
<ProgressBar android:id="@+id/pb_loading"
    style="?android:attr/progressBarStyleHorizontal"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:max="100" />
```
```kotlin
pb.progress = newValue  // 0-100
// Or for indeterminate:
pb.isIndeterminate = true
```

### RatingBar — Star rating
```xml
<RatingBar android:id="@+id/rb_rating"
    android:layout_width="wrap_content"
    android:layout_height="wrap_content"
    android:numStars="5" android:stepSize="0.5" />
```
```kotlin
rb.onRatingBarChangeListener = RatingBar.OnRatingBarChangeListener { _, rating, _ ->
    // rating is Float
}
```

### Spinner — Dropdown selector
```kotlin
val spinner = findViewById<Spinner>(R.id.sp_city)
val items = listOf("北京", "上海", "广州")
val adapter = ArrayAdapter(this, android.R.layout.simple_spinner_item, items)
adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
spinner.adapter = adapter
spinner.onItemSelectedListener = object : AdapterView.OnItemSelectedListener {
    override fun onItemSelected(parent: AdapterView<*>?, view: View?, pos: Int, id: Long) {}
    override fun onNothingSelected(parent: AdapterView<*>?) {}
}
```

## Layout containers

### LinearLayout — Vertical/horizontal stacking
```xml
<LinearLayout android:orientation="vertical"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:padding="16dp">
    <!-- children stacked vertically -->
</LinearLayout>
```

### ScrollView — Scrollable content
Wrap a LinearLayout with ScrollView for scrollable forms:
```xml
<ScrollView android:layout_width="match_parent"
    android:layout_height="match_parent">
    <LinearLayout ...>
        <!-- scrollable content -->
    </LinearLayout>
</ScrollView>
```

## Common patterns

1. **findViewById** — Obtaining view references (Kotlin synthetic is deprecated)
2. **setOnClickListener** — Handling button clicks
3. **Toast.makeText(context, text, duration).show()** — Brief feedback messages
4. **XML attribute variants** — `android:` prefix for framework, `app:` for support lib
5. **dp vs sp** — dp for dimensions, sp for text sizes (respects user font settings)
