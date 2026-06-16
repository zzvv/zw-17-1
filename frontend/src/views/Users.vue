<template>
  <div>
    <el-row justify="space-between" class="mb-4">
      <el-select v-model="filter.role" placeholder="角色" clearable style="width: 140px" @change="load">
        <el-option label="管理员" value="admin" />
        <el-option label="经理" value="manager" />
        <el-option label="员工" value="staff" />
        <el-option label="业主" value="owner" />
      </el-select>
      <el-button type="primary" @click="dialogVisible = true" :icon="Plus">新增用户</el-button>
    </el-row>
    <el-table :data="users" border v-loading="loading">
      <el-table-column prop="username" label="用户名" />
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="role" label="角色" width="100">
        <template #default="{ row }">
          <el-tag :type="row.role === 'owner' ? 'success' : row.role === 'admin' ? 'danger' : 'primary'" size="small">
            {{ roleLabel(row.role) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'info'">{{ row.is_active ? '正常' : '禁用' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button v-if="row.role === 'owner'" type="primary" size="small" @click="openHouseBind(row)">绑定房屋</el-button>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog v-model="dialogVisible" title="新增用户" width="450px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="密码"><el-input v-model="form.password" type="password" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.real_name" /></el-form-item>
        <el-form-item label="电话"><el-input v-model="form.phone" /></el-form-item>
        <el-form-item label="角色">
          <el-select v-model="form.role" style="width: 100%">
            <el-option label="管理员" value="admin" />
            <el-option label="经理" value="manager" />
            <el-option label="员工" value="staff" />
            <el-option label="业主" value="owner" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="houseBindVisible" :title="currentUser?.real_name + ' - 房屋绑定'" width="700px">
      <div class="mb-4">
        <el-form :inline="true">
          <el-form-item label="小区">
            <el-select v-model="bindFilter.community_id" placeholder="选择小区" clearable @change="loadHouses">
              <el-option v-for="c in communities" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="楼栋">
            <el-select v-model="bindFilter.building_id" placeholder="选择楼栋" clearable @change="loadHouses">
              <el-option v-for="b in buildings" :key="b.id" :label="b.name" :value="b.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="房号">
            <el-select v-model="bindFilter.house_id" placeholder="选择房屋" filterable>
              <el-option v-for="h in houseList" :key="h.id" :label="h.unit_no + ' ' + h.floor + '楼 ' + h.room_no + ' - ' + (h.owner_name || '空置')" :value="h.id" />
            </el-select>
          </el-form-item>
          <el-form-item label="关系">
            <el-select v-model="bindFilter.relation_type" style="width: 120px">
              <el-option label="业主" value="owner" />
              <el-option label="租户" value="tenant" />
              <el-option label="家属" value="family" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :disabled="!bindFilter.house_id" @click="bindHouse">绑定</el-button>
          </el-form-item>
        </el-form>
      </div>
      <el-table :data="boundHouses" border>
        <el-table-column label="小区">
          <template #default="{ row }">{{ row.house?.community?.name }}</template>
        </el-table-column>
        <el-table-column label="楼栋">
          <template #default="{ row }">{{ row.house?.building?.name }}</template>
        </el-table-column>
        <el-table-column label="单元" prop="house.unit_no" width="80" />
        <el-table-column label="楼层" prop="house.floor" width="80" />
        <el-table-column label="房号" prop="house.room_no" width="100" />
        <el-table-column label="关系" width="100">
          <template #default="{ row }">
            <el-tag size="small">{{ { owner: '业主', tenant: '租户', family: '家属' }[row.relation_type] || row.relation_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="unbindHouse(row)">解绑</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="boundHouses.length === 0" description="暂无绑定房屋" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '../api/request.js'

const loading = ref(false)
const users = ref([])
const communities = ref([])
const buildings = ref([])
const houseList = ref([])
const boundHouses = ref([])
const dialogVisible = ref(false)
const houseBindVisible = ref(false)
const currentUser = ref(null)
const filter = ref({ role: '' })
const bindFilter = reactive({ community_id: '', building_id: '', house_id: '', relation_type: 'owner' })
const form = ref({ username: '', password: '', real_name: '', phone: '', role: 'owner' })

function roleLabel(r) { return { admin: '管理员', manager: '经理', staff: '员工', owner: '业主' }[r] || r }

async function load() {
  loading.value = true
  const params = {}
  if (filter.value.role) params.role = filter.value.role
  users.value = await request.get('/users', { params })
  loading.value = false
}

async function loadCommunities() {
  communities.value = await request.get('/communities')
}

async function loadHouses() {
  const params = {}
  if (bindFilter.community_id) params.community_id = bindFilter.community_id
  if (bindFilter.building_id) params.building_id = bindFilter.building_id
  houseList.value = await request.get('/houses', { params })
  buildings.value = bindFilter.community_id ? await request.get(`/communities/${bindFilter.community_id}/buildings`) : []
}

async function submit() {
  await request.post('/users', form.value)
  ElMessage.success('创建成功')
  dialogVisible.value = false
  form.value = { username: '', password: '', real_name: '', phone: '', role: 'owner' }
  load()
}

async function openHouseBind(row) {
  currentUser.value = row
  bindFilter.community_id = ''
  bindFilter.building_id = ''
  bindFilter.house_id = ''
  bindFilter.relation_type = 'owner'
  await loadBoundHouses()
  await loadHouses()
  houseBindVisible.value = true
}

async function loadBoundHouses() {
  boundHouses.value = await request.get(`/users/${currentUser.value.id}/houses`)
}

async function bindHouse() {
  await request.post('/users/houses/bind', {
    user_id: currentUser.value.id,
    house_id: bindFilter.house_id,
    relation_type: bindFilter.relation_type,
    is_primary: boundHouses.value.length === 0
  })
  ElMessage.success('绑定成功')
  bindFilter.house_id = ''
  await loadBoundHouses()
}

async function unbindHouse(row) {
  await ElMessageBox.confirm('确认解绑该房屋？', '解绑确认', { type: 'warning' })
  await request.delete(`/users/houses/${row.id}`)
  ElMessage.success('解绑成功')
  await loadBoundHouses()
}

onMounted(async () => {
  await loadCommunities()
  load()
})
</script>
