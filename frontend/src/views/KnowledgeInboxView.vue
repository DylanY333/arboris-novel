<template>
  <div class="p-6 space-y-4">
    <h1 class="text-2xl font-bold text-gray-800">Knowledge Inbox</h1>
    <p class="text-sm text-gray-500">新資料入口，待處理清單（骨架占位）。</p>
    <div class="bg-white shadow rounded-lg p-4 border border-gray-200">
      <p class="text-sm text-gray-700">將檔案放入 <code>knowledge/Inbox/ToProcess</code>，稍後執行 ingest 腳本。</p>
      <ol class="list-decimal list-inside text-sm text-gray-600 mt-2 space-y-1">
        <li>上傳或拖拽檔案到指定目錄</li>
        <li>觸發 ingest 腳本 / 後端任務</li>
        <li>審視分類結果與索引</li>
      </ol>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>
