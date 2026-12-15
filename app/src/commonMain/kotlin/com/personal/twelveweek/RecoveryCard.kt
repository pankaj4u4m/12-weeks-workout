package com.personal.twelveweek

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.personal.twelveweek.storage.RawPreferenceStore
import kotlin.math.roundToInt

/** Optional daily self-report. Stored only in the device's local preferences. */
@Composable
fun RecoveryCard() {
    val store = remember { RawPreferenceStore("twelve_week_recovery") }
    val date = todayIso()
    var history by remember { mutableStateOf(store.getString("history").orEmpty().lineSequence()
        .mapNotNull { line ->
            val parts = line.split("|")
            if (parts.size == 5 && parts.drop(1).all { (it.toIntOrNull() ?: -1) in 0..10 })
                parts[0] to parts.drop(1).map { it.toInt() }
            else null
        }.toMap()) }
    val saved = history[date]
    var expanded by remember { mutableStateOf(false) }
    var values by remember(date) { mutableStateOf(saved ?: listOf(0, 0, 0, 0)) }
    val labels = listOf("Knee discomfort", "Calf tightness", "Hamstring tightness", "Upper-back tightness")
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Recovery check-in", style = MaterialTheme.typography.titleLarge)
            Text("Progress is moving comfortably, not pushing through pain.", style = MaterialTheme.typography.bodyMedium)
            if (saved != null) Text("Today's knee discomfort: ${saved[0]}/10")
            val recent = history.toList().sortedBy { it.first }.takeLast(7)
            if (recent.isNotEmpty()) {
                Text("Recent knee scores (last 7 check-ins)", style = MaterialTheme.typography.labelMedium)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                    recent.forEach { (day, scores) ->
                        Column(Modifier.weight(1f)) {
                            Text(scores[0].toString(), style = MaterialTheme.typography.labelLarge)
                            LinearProgressIndicator(progress = { scores[0] / 10f }, modifier = Modifier.fillMaxWidth())
                            Text(day.takeLast(5), style = MaterialTheme.typography.labelSmall)
                        }
                    }
                }
            }
            OutlinedButton(onClick = { expanded = !expanded }, modifier = Modifier.fillMaxWidth()) {
                Text(if (expanded) "Close" else if (saved == null) "How do you feel today?" else "Edit today's check-in")
            }
            if (expanded) {
                Text("0 = none, 10 = strongest. Skip if you prefer.", style = MaterialTheme.typography.bodySmall)
                labels.forEachIndexed { index, label ->
                    Text("$label: ${values[index]}/10")
                    Slider(value = values[index].toFloat(), onValueChange = { v ->
                        values = values.toMutableList().also { it[index] = v.roundToInt() }
                    }, valueRange = 0f..10f, steps = 9)
                }
                Button(onClick = {
                    history = (history + (date to values)).toList().sortedBy { it.first }.takeLast(365).toMap()
                    store.putString("history", history.entries.joinToString("\n") { (day, scores) -> day + "|" + scores.joinToString("|") })
                    expanded = false
                }, modifier = Modifier.fillMaxWidth()) { Text("Save check-in") }
                Text("If symptoms worsen, reduce or stop the provoking movement. Rest counts. Persistent symptoms deserve a clinician's assessment.", style = MaterialTheme.typography.bodySmall)
            }
            Text("Saved on this device only.", style = MaterialTheme.typography.labelSmall)
        }
    }
}
