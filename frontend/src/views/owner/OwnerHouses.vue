<template>
  <div>
    <el-table :data="houses" border v-loading="loading">
      <el-table-column label="小区" prop="community_name" />
      <el-table-column label="楼栋" prop="building_name" />
      <el-table-column label="单元" prop="unit_no" width="100" />
      <el-table-column label="楼层" prop="floor" width="80" />
      <el-table-column label="房号" prop="room_no" width="100" />
      <el-table-column label="建筑面积" width="120">
        <template #default="{ row }">{{ row.area_sqm }} ㎡</template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && houses.length === 0" description="暂无绑定房屋，请联系物业管理员进行房屋绑定" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../../api/request.js'

const loading = ref(false)
const houses = ref([])

async function load() {
  loading.value = true
  houses.value = await request.get('/users/my/houses')
  loading.value = false
}

onMounted(load)
</script>
