<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待审批" value="pending" />
        <el-option label="已批准" value="approved" />
        <el-option label="已拒绝" value="rejected" />
        <el-option label="已签到" value="checked_in" />
        <el-option label="已签离" value="checked_out" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">预约访客</el-button>
    </el-row>
    <el-table :data="visitors" border v-loading="loading">
      <el-table-column prop="visitor_name" label="访客姓名" />
      <el-table-column prop="visitor_phone" label="电话" />
      <el-table-column label="拜访房屋">
        <template #default="{ row }">
          {{ row.house?.building?.name }} {{ row.house?.unit_no }} {{ row.house?.floor }}楼 {{ row.house?.room_no }}
        </template>
      </el-table-column>
      <el-table-column prop="visit_date" label="到访时间" width="170">
        <template #default="{ row }">{{ formatDateTime(row.visit_date) }}</template>
      </el-table-column>
      <el-table-column prop="visit_purpose" label="事由" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <template v-if="row.status === 'pending'">
            <el-button type="success" size="small" @click="approve(row, true)">批准</el-button>
            <el-button type="danger" size="small" @click="approve(row, false)">拒绝</el-button>
          </template>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && visitors.length === 0" description="暂无访客记录" />

    <el-dialog v-model="dialogVisible" title="预约访客" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="拜访房屋" required>
          <el-select v-model="form.house_id" style="width: 100%">
            <el-option v-for="h in myHouses" :key="h.house_id" :label="h.building_name + ' ' + h.unit_no + ' ' + h.floor + '楼 ' + h.room_no" :value="h.house_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="访客姓名" required>
          <el-input v-model="form.visitor_name" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="form.visitor_phone" />
        </el-form-item>
        <el-form-item label="到访时间" required>
          <el-date-picker v-model="form.visit_date" type="datetime" style="width: 100%" />
        </el-form-item>
        <el-form-item label="来访事由">
          <el-input v-model="form.visit_purpose" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../api/request.js'

const loading = ref(false)
const visitors = ref([])
const myHouses = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const form = ref({ house_id: '', visitor_name: '', visitor_phone: '', visit_date: '', visit_purpose: '' })

function statusLabel(s) { return { pending: '待审批', approved: '已批准', rejected: '已拒绝', checked_in: '已签到', checked_out: '已签离' }[s] || s }
function statusType(s) { return { pending: 'warning', approved: 'success', rejected: 'danger', checked_in: 'primary', checked_out: 'info' }[s] || '' }
function formatDateTime(d) { if (!d) return '-'; return new Date(d).toLocaleString() }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  visitors.value = await request.get('/visitors', { params })
  loading.value = false
}

async function loadMyHouses() {
  myHouses.value = await request.get('/users/my/houses')
  if (myHouses.value.length > 0 && !form.value.house_id) {
    form.value.house_id = myHouses.value[0].house_id
  }
}

async function submit() {
  if (!form.value.house_id || !form.value.visitor_name || !form.value.visit_date) {
    ElMessage.warning('请填写必填项')
    return
  }
  const house = myHouses.value.find(h => h.house_id === form.value.house_id)
  await request.post('/visitors', {
    community_id: house.community_id,
    house_id: form.value.house_id,
    visitor_name: form.value.visitor_name,
    visitor_phone: form.value.visitor_phone,
    visit_date: form.value.visit_date,
    visit_purpose: form.value.visit_purpose
  })
  ElMessage.success('预约成功，等待审批')
  dialogVisible.value = false
  form.value = { house_id: myHouses.value[0]?.house_id || '', visitor_name: '', visitor_phone: '', visit_date: '', visit_purpose: '' }
  load()
}

async function approve(row, approved) {
  const text = approved ? '批准' : '拒绝'
  await ElMessageBox.confirm(`确认${text}该访客？`, '审批确认', { type: approved ? 'success' : 'warning' })
  await request.post(`/visitors/${row.id}/approve`, { approved })
  ElMessage.success(`${text}成功`)
  load()
}

onMounted(async () => {
  await loadMyHouses()
  load()
})
</script>
