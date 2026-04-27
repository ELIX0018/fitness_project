<template>
  <div>
    <div class="page-title">预约大厅</div>
    <p class="subtitle">您可以在此查看用户发布的预约需求并申请陪练</p>

    <el-card class="page-card">
      <el-table :data="publishedSlots" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="发布用户" width="120">
          <template #default="{ row }">
            <div class="user-info">
              <el-avatar :size="28" icon="User" />
              <span>{{ row.user_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="锻炼信息" min-width="200">
          <template #default="{ row }">
            <div class="workout-info">
              <el-tag :type="getCategoryType(row.category_name)" size="small" style="margin-right: 8px">
                {{ row.category_name }}
              </el-tag>
              <span>{{ row.workout_item_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="week_start" label="周开始日期" width="120">
          <template #default="{ row }">
            {{ formatDate(row.week_start) }}
          </template>
        </el-table-column>
        <el-table-column prop="day_of_week" label="星期" width="80">
          <template #default="{ row }">
            {{ getDayOfWeek(row.day_of_week) }}
          </template>
        </el-table-column>
        <el-table-column prop="time_slot" label="时间段" width="80" />
        <el-table-column prop="duration_minutes" label="时长" width="80">
          <template #default="{ row }">
            {{ row.duration_minutes }}分钟
          </template>
        </el-table-column>
        <el-table-column label="申请状态" width="120">
          <template #default="{ row }">
            <span v-if="hasApplied(row)" style="color: #409eff">已申请</span>
            <span v-else style="color: #909399">未申请</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              :disabled="hasApplied(row)"
              @click="openApplyDialog(row)"
            >
              {{ hasApplied(row) ? '已申请' : '申请陪练' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="publishedSlots.length === 0 && !loading" description="暂无人发布预约需求" />
    </el-card>

    <el-dialog v-model="applyDialogVisible" title="申请陪练" width="450px">
      <el-form label-width="100px">
        <el-form-item label="申请留言">
          <el-input
            v-model="applyForm.message"
            type="textarea"
            :rows="4"
            placeholder="请输入您的留言（可选，可介绍您的优势）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="applyDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submittingApplication" @click="submitApplication">
          提交申请
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { api } from '@/api'

const userStore = useUserStore()

const publishedSlots = ref([])
const loading = ref(false)

const applyDialogVisible = ref(false)
const currentSlot = ref(null)
const submittingApplication = ref(false)

const applyForm = ref({
  message: ''
})

const getCategoryType = (categoryName) => {
  const types = {
    '有氧': 'success',
    '无氧': 'primary',
    '健美': 'warning'
  }
  return types[categoryName] || 'info'
}

const getDayOfWeek = (index) => {
  const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
  return days[index] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const hasApplied = (slot) => {
  if (!slot.applications || !userStore.user?.coach_profile?.id) return false
  const coachId = userStore.user.coach_profile.id
  return slot.applications.some(app => app.coach_id === coachId && app.status !== 'rejected')
}

const fetchPublishedSlots = async () => {
  loading.value = true
  try {
    const response = await api.get('/workouts/hall')
    publishedSlots.value = response.data
  } catch (error) {
    console.error('Failed to fetch published slots:', error)
  } finally {
    loading.value = false
  }
}

const openApplyDialog = (slot) => {
  currentSlot.value = slot
  applyForm.value.message = ''
  applyDialogVisible.value = true
}

const submitApplication = async () => {
  if (!currentSlot.value) return
  
  submittingApplication.value = true
  try {
    await api.post(`/workouts/slots/${currentSlot.value.id}/apply`, {
      message: applyForm.value.message
    })
    
    ElMessage.success('申请已提交')
    applyDialogVisible.value = false
    fetchPublishedSlots()
  } catch (error) {
    console.error('Failed to submit application:', error)
  } finally {
    submittingApplication.value = false
  }
}

onMounted(() => {
  fetchPublishedSlots()
})
</script>

<style scoped>
.subtitle {
  color: #909399;
  font-size: 14px;
  margin: -16px 0 20px 0;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.workout-info {
  display: flex;
  align-items: center;
}
</style>
