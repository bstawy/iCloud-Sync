package io.github.yashwanthkamireddi.skykeep.sync

import android.os.ParcelFileDescriptor
import java.io.File
import java.io.IOException
import java.util.UUID

// MODE_READ_WRITE includes the read bit. Only its write bit authorizes staging.
internal fun opensForWrite(mode: Int): Boolean =
  mode and ParcelFileDescriptor.MODE_WRITE_ONLY != 0

internal fun finishDriveCache(copy: File?, conflicted: Boolean, settled: Boolean) {
  if (copy == null) return
  if (conflicted) {
    // The sender uploaded a sibling. Preserve the old bytes outside the lookup path
    // so neither reads nor later edits can reuse them as the current original.
    if (copy.exists() && !copy.renameTo(File(copy.parentFile, ".stale-${UUID.randomUUID()}"))) {
      throw IOException("Could not retire conflicted Drive cache entry")
    }
  } else if (settled) {
    copy.setLastModified(System.currentTimeMillis())
  }
}
