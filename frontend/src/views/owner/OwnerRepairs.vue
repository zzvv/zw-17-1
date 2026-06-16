<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待处理" value="pending" />
        <el-option label="已派单" value="assigned" />
        <el-option label="处理中" value="processing" />
        <el-option label="已完成" value="completed" />
        <el-option label="已关闭" value="closed" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">提交报修</el-button>
    </el-row>
    <el-table :data="repairs" border v-loading="loading">
      <el-table-column prop="order_no" label="工单号" width="150" />
      <el-table-column label="房屋">
        <template #default="{ row }">
          {{ row.house?.building?.name }} {{ row.house?.unit_no }} {{ row.house?.floor }}楼 {{ row.house?.room_no }}
        </template>
      </el-table-column>
      <el-table-column prop="category" label="类型" width="100" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)" size="small">{{ statusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="assignee.real_name" label="处理人" width="100" />
      <el-table-column prop="estimated_cost" label="预估费用" width="100">
        <template #default="{ row }">¥{{ row.estimated_cost || 0 }}</template>
      </el-table-column>
      <el-table-column prop="actual_cost" label="实际费用" width="100">
        <template #default="{ row }">¥{{ row.actual_cost || 0 }}</template>
      </el-table-column>
      <el-table-column prop="created_at" label="提交时间" width="160">
        <template #default="{ row }">{{ formatDateTime(row.created_at) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="140">
        <template #default="{ row }">
          <el-button v-if="row.status === 'completed'" type="success" size="small" @click="close(row)">评价关闭</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && repairs.length === 0" description="暂无报修记录" />

    <el-dialog v-model="dialogVisible" title="提交报修" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="报修房屋" required>
          <el-select v-model="form.house_id" style="width: 100%">
            <el-option v-for="h in myHouses" :key="h.house_id" :label="h.building_name + ' ' + h.unit_no + ' ' + h.floor + '楼 ' + h.room_no" :value="h.house_id" />
          </el-select>
        </el-form-item>
        <el-form-item label="报修类型" required>
          <el-select v-model="form.category" style="width: 100%">
            <el-option label="水电" value="水电" />
            <el-option label="门窗" value="门窗" />
            <el-option label="墙面" value="墙面" />
            <el-option label="家电" value="家电" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="问题描述" required>
          <el-input v-model="form.description" type="textarea" placeholder="请详细描述问题" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">提交</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="closeDialogVisible" title="评价工单" width="500px">
      <el-form :model="closeForm" label-width="80px">
        <el-form-item label="满意度">
          <el-rate v-model="closeForm.rating" />
        </el-form-item>
        <el-form-item label="反馈意见">
          <el-input v-model="closeForm.feedback" type="textarea" placeholder="请输入您的反馈" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="closeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitClose">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import request from '../../api/request.js'
import { useUserStore } from '../../stores/user.js'

const userStore = useUserStore()
const loading = ref(false)
const repairs = ref([])
const myHouses = ref([])
const filter = ref({ status: '' })
const dialogVisible = ref(false)
const closeDialogVisible = ref(false)
const currentRepair = ref(null)
const form = ref({ house_id: '', category: '', description: '' })
const closeForm = reactive({ rating: 5, feedback: '' })

function statusLabel(s) { return { pending: '待处理', assigned: '已派单', processing: '处理中', completed: '已完成', closed: '已关闭' }[s] || s }
function statusType(s) { return { pending: 'danger', assigned: 'warning', processing: 'primary', completed: 'success', closed: 'info' }[s] || '' }
function formatDateTime(d) { if (!d) return '-'; return new Date(d).toLocaleString() }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  repairs.value = await request.get('/repairs', { params })
  loading.value = false
}

async function loadMyHouses() {
  myHouses.value = await request.get('/users/my/houses')
  if (myHouses.value.length > 0 && !form.value.house_id) {
    form.value.house_id = myHouses.value[0].house_id
    form.value.community_id = myHouses.value[0].community_id
  }
}

async function submit() {
  if (!form.value.house_id) {
    ElMessage.warning('请选择报修房屋')
    return
  }
  if (!form.value.description) {
    ElMessage.warning('请填写问题描述')
    return
  }
  const house = myHouses.value.find(h => h.house_id === form.value.house_id)
  await request.post('/repairs', {
    community_id: house.community_id,
    house_id: form.value.house_id,
    category: form.value.category,
    description: form.value.description,
    reporter_name: userStore.userInfo?.real_name,
    reporter_phone: userStore.userInfo?.phone
  })
  ElMessage.success('提交成功')
  dialogVisible.value = false
  form.value = { house_id: myHouses.value[0]?.house_id || '', category: '', description: '' }
  load()
}

function close(row) {
  currentRepair.value = row
  closeForm.rating = 5
  closeForm.feedback = ''
  closeDialogVisible.value = true
}

async function submitClose() {
  await request.post(`/repairs/${currentRepair.value.id}/close`, closeForm)
  ElMessage.success('感谢您的反馈')
  closeDialogVisible.value = false
  load()
}

onMounted(async () => {
  await loadMyHouses()
  load()
})
</script>
