<template>
  <div v-if="data">
    <el-row :gutter="16">
      <el-col :span="6" v-for="item in statCards" :key="item.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-value" :style="{ color: item.color }">{{ item.value }}</div>
          <div class="stat-label">{{ item.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span>我的房屋</span>
              <el-button type="primary" link @click="$router.push('/owner/houses')">查看全部</el-button>
            </div>
          </template>
          <el-table :data="data.houses" size="small" :show-header="false">
            <el-table-column label="房屋信息">
              <template #default="{ row }">
                <div>
                  <strong>{{ row.community_name }} {{ row.building_name }} {{ row.unit_no }} {{ row.floor }}楼 {{ row.room_no }}</strong>
                  <div style="color:#999;font-size:12px;">建筑面积：{{ row.area_sqm }}㎡</div>
                </div>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="data.houses.length === 0" description="暂无绑定房屋，请联系物业" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span>待缴账单</span>
              <el-button type="primary" link @click="$router.push('/owner/bills')">去缴费</el-button>
            </div>
          </template>
          <el-table :data="data.unpaid_bills_list" size="small">
            <el-table-column prop="bill_no" label="账单号" width="140" />
            <el-table-column prop="fee_item.name" label="项目" />
            <el-table-column prop="amount" label="金额" width="80">
              <template #default="{ row }">¥{{ row.amount }}</template>
            </el-table-column>
            <el-table-column prop="due_date" label="截止日期" width="100">
              <template #default="{ row }">{{ formatDate(row.due_date) }}</template>
            </el-table-column>
          </el-table>
          <el-empty v-if="data.unpaid_bills_list.length === 0" description="暂无待缴账单" />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="mt-4">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span>最新报修</span>
              <el-button type="primary" link @click="$router.push('/owner/repairs')">全部工单</el-button>
            </div>
          </template>
          <el-table :data="data.recent_repairs" size="small">
            <el-table-column prop="order_no" label="工单号" width="140" />
            <el-table-column prop="category" label="类型" width="80" />
            <el-table-column prop="status" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="repairStatusType(row.status)" size="small">{{ repairStatusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="data.recent_repairs.length === 0" description="暂无报修记录" />
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span>小区公告</span>
              <el-button type="primary" link @click="$router.push('/owner/announcements')">全部公告</el-button>
            </div>
          </template>
          <el-table :data="data.announcements" size="small" :show-header="false">
            <el-table-column label="公告">
              <template #default="{ row }">
                <div>
                  <el-tag v-if="row.is_top" type="danger" size="small" effect="plain" style="margin-right:6px;">置顶</el-tag>
                  <strong>{{ row.title }}</strong>
                  <div style="color:#999;font-size:12px;">{{ formatDate(row.created_at) }}</div>
                </div>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="data.announcements.length === 0" description="暂无公告" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import request from '../../api/request.js'

const data = ref(null)

const statCards = computed(() => {
  if (!data.value) return []
  const s = data.value.stats
  return [
    { label: '我的房屋', value: s.total_houses, color: '#409eff' },
    { label: '待缴账单', value: s.unpaid_bills, color: '#e6a23c' },
    { label: '待缴金额', value: '¥' + s.unpaid_amount, color: '#f56c6c' },
    { label: '待处理事项', value: s.pending_repairs + s.pending_visitors, color: '#67c23a' },
  ]
})

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleDateString()
}
function repairStatusType(s) {
  const map = { pending: 'danger', assigned: 'warning', processing: 'primary', completed: 'success', closed: 'info' }
  return map[s] || ''
}
function repairStatusLabel(s) {
  const map = { pending: '待处理', assigned: '已派单', processing: '处理中', completed: '已完成', closed: '已关闭' }
  return map[s] || s
}

async function load() {
  data.value = await request.get('/dashboard/owner')
}

onMounted(load)
</script>

<style scoped>
.stat-card { text-align: center; }
.stat-value { font-size: 28px; font-weight: bold; margin-bottom: 4px; }
.stat-label { font-size: 13px; color: #999; }
.mt-4 { margin-top: 16px; }
</style>
