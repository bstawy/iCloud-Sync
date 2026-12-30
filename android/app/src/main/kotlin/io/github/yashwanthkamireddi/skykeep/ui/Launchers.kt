package io.github.yashwanthkamireddi.skykeep.ui

import android.content.ComponentName
import android.content.Context
import android.content.pm.PackageManager
import io.github.yashwanthkamireddi.skykeep.ui.shell.Tab

/**
 * Each app's own launcher entry (the activity-aliases in AndroidManifest.xml) names its app in
 * this meta-data; MainActivity reads it from the entry that opened it. Upstream removed the
 * per-app entries in v0.3.0; iCloud Sync keeps them as fork-only code, with iCloud Sync's own
 * icons on every entry.
 */
const val LAUNCHER_APP = "io.github.yashwanthkamireddi.skykeep.APP"

/**
 * The tab an app's launcher entry opens: its meta-data value to the tab. Nothing (iCloud Sync's
 * own entry, or a value no tab has) leaves iCloud Sync where the person last was.
 */
internal fun tabFor(app: String?): Tab? = when (app) {
  "reminders" -> Tab.Reminders
  "notes" -> Tab.Notes
  "photos" -> Tab.Photos
  "drive" -> Tab.Drive
  else -> null
}

/**
 * Account › Settings › Show each app in the app drawer: on, the drawer has iCloud Sync and
 * each app's own entry; off, only iCloud Sync, every app still inside it as a tab. The entries'
 * enabled state is Android's own and the only record of the choice, so nothing else is kept.
 * MainActivity is never touched, and the long-press shortcuts and widgets open it by name, so
 * they work either way. A home-screen icon of an entry goes with it, as the launcher removes it.
 */
internal object LauncherEntries {
  private val names = listOf("Reminders", "Notes", "Photos", "Drive")

  /** The activity-aliases in AndroidManifest.xml: the package is the build's (".verify" too), the classes the namespace's. */
  private fun components(context: Context) =
    names.map { ComponentName(context.packageName, "io.github.yashwanthkamireddi.skykeep.$it") }

  /** On unless turned off: an entry Android was never told about is as the manifest has it, shown. */
  fun shown(context: Context): Boolean = components(context).any {
    context.packageManager.getComponentEnabledSetting(it) != PackageManager.COMPONENT_ENABLED_STATE_DISABLED
  }

  /** DEFAULT rather than ENABLED when shown: back to the manifest's own, as if never changed. iCloud Sync keeps running. */
  fun show(context: Context, on: Boolean) {
    val state = if (on) PackageManager.COMPONENT_ENABLED_STATE_DEFAULT else PackageManager.COMPONENT_ENABLED_STATE_DISABLED
    for (c in components(context)) context.packageManager.setComponentEnabledSetting(c, state, PackageManager.DONT_KILL_APP)
  }
}
