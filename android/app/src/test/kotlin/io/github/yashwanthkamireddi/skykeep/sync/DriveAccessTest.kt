package io.github.yashwanthkamireddi.skykeep.sync

import android.os.ParcelFileDescriptor
import org.junit.Assert.*
import org.junit.Test
import org.junit.Rule
import org.junit.rules.TemporaryFolder

class DriveAccessTest {
  @get:Rule val folder = TemporaryFolder()

  @Test fun readsNeverStageUploads() {
    assertFalse(opensForWrite(ParcelFileDescriptor.MODE_READ_ONLY))
  }

  @Test fun editsStillUseTheWriteJournal() {
    for (mode in listOf(ParcelFileDescriptor.MODE_WRITE_ONLY, ParcelFileDescriptor.MODE_READ_WRITE)) {
      assertTrue(opensForWrite(mode))
      assertTrue(opensForWrite(mode or ParcelFileDescriptor.MODE_CREATE or ParcelFileDescriptor.MODE_TRUNCATE))
      assertTrue(opensForWrite(mode or ParcelFileDescriptor.MODE_APPEND))
    }
  }

  @Test fun conflictRetiresOriginalCacheWithoutLosingBytes() {
    for (settled in listOf(false, true)) {
      val dir = folder.newFolder()
      val file = dir.resolve("example.bin").apply { writeText("old") }
      finishDriveCache(file, conflicted = true, settled = settled)
      assertFalse(file.exists())
      assertEquals("old", dir.listFiles()!!.single().readText())
    }
  }

  @Test fun onlyCompletedOriginalSavesRefreshCache() {
    val file = folder.newFile()
    assertTrue(file.setLastModified(10000L))
    finishDriveCache(file, conflicted = false, settled = false)
    assertEquals(10000L, file.lastModified())
    finishDriveCache(file, conflicted = false, settled = true)
    assertTrue(file.lastModified() > 10000L)
  }
}
