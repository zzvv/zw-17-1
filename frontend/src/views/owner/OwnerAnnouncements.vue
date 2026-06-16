<template>
  <div>
    <el-table :data="announcements" border v-loading="loading">
      <el-table-column label="标题" min-width="200">
        <template #default="{ row }">
          <el-tag v-if="row.is_top" type="danger" size="small" effect="plain" style="margin-right:6px;">置顶</el-tag>
          <strong>{{ row.title }}</strong>
        </template>
      </el-table-column>
      <el-table-column label="所属小区" prop="community.name" width="150" />
      <el-table-column label="浏览量" prop="view_count" width="100" />
      <el-table-column label="发布时间" width="160">
        <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button type="primary" size="small" @click="detailVisible = true; current = row">查看</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && announcements.length === 0" description="暂无公告" />

    <el-dialog v-model="detailVisible" :title="current?.title" width="600px">
      <div style="margin-bottom:12px;color:#999;font-size:12px;">
        <span>发布时间：{{ formatDateTime(current?.created_at) }}</span>
        <span style="margin-left:20px;">浏览量：{{ current?.view_count }}</span>
        <span v-if="current?.community" style="margin-left:20px;">小区：{{ current.community.name }}</span>
      </div>
      <div style="line-height:1.8;white-space:pre-wrap;">{{ current?.content }}</div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request.js'

const loading = ref(false)
const announcements = ref([])
const detailVisible = ref(false)
const current = ref(null)

function formatDateTime(d) { if (!d) return '-'; return new Date(d).toLocaleString() }

async function load() {
  loading.value = true
  announcements.value = await request.get('/announcements')
  loading.value = false
}

onMounted(load)
</script>
