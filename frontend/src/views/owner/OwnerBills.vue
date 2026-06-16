<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.status" placeholder="状态" clearable style="width: 140px" @change="load">
        <el-option label="待缴" value="unpaid" />
        <el-option label="已缴" value="paid" />
        <el-option label="逾期" value="overdue" />
      </el-select>
    </el-row>
    <el-table :data="bills" border v-loading="loading">
      <el-table-column prop="bill_no" label="账单号" width="160" />
      <el-table-column label="房屋">
        <template #default="{ row }">
          {{ row.house?.building?.name }} {{ row.house?.unit_no }} {{ row.house?.floor }}楼 {{ row.house?.room_no }}
        </template>
      </el-table-column>
      <el-table-column prop="fee_item.name" label="收费项目" />
      <el-table-column label="周期">
        <template #default="{ row }">
          {{ formatDate(row.period_start) }} 至 {{ formatDate(row.period_end) }}
        </template>
      </el-table-column>
      <el-table-column prop="amount" label="应收" width="100">
        <template #default="{ row }">¥{{ row.amount }}</template>
      </el-table-column>
      <el-table-column prop="late_fee" label="滞纳金" width="100">
        <template #default="{ row }">¥{{ row.late_fee }}</template>
      </el-table-column>
      <el-table-column prop="paid_amount" label="已缴" width="100">
        <template #default="{ row }">¥{{ row.paid_amount }}</template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'paid' ? 'success' : row.status === 'overdue' ? 'danger' : 'warning'">
            {{ statusLabel(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="due_date" label="截止日期" width="120">
        <template #default="{ row }">{{ formatDate(row.due_date) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
          <el-button v-if="row.status !== 'paid'" type="primary" size="small" @click="pay(row)">缴费</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-empty v-if="!loading && bills.length === 0" description="暂无账单记录" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../../api/request.js'

const loading = ref(false)
const bills = ref([])
const filter = ref({ status: '' })

function statusLabel(s) { return { unpaid: '待缴', paid: '已缴', overdue: '逾期' }[s] || s }
function formatDate(d) { if (!d) return '-'; return new Date(d).toLocaleDateString() }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.status) params.status = filter.value.status
  bills.value = await request.get('/fees/bills', { params })
  loading.value = false
}

async function pay(row) {
  const total = Number(row.amount) + Number(row.late_fee) - Number(row.paid_amount)
  await ElMessageBox.confirm(`确认缴费 ¥${total.toFixed(2)}？`, '缴费确认', { type: 'warning' })
  await request.post(`/fees/bills/${row.id}/pay`, { bill_id: row.id, amount: total, payment_method: 'online' })
  ElMessage.success('缴费成功')
  load()
}

onMounted(load)
</script>
