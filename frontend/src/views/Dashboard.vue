<template>
  <div>
    <div class="page-title">
      欢迎回来，{{ user?.name }}
      <el-tag :type="isCoach ? 'warning' : 'primary'" style="margin-left: 12px">
        {{ isCoach ? '教练' : '健身者' }}
      </el-tag>
    </div>
    
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" :style="{ background: '#409eff' }">
            <el-icon :size="24"><Calendar /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.plans }}</div>
            <div class="stat-label">锻炼计划</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" :style="{ background: '#67c23a' }">
            <el-icon :size="24"><Check /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.completed }}</div>
            <div class="stat-label">已完成</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" :style="{ background: '#e6a23c' }">
            <el-icon :size="24"><Clock /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.pending }}</div>
            <div class="stat-label">待确认</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-icon" :style="{ background: '#f56c6c' }">
            <el-icon :size="24"><Star /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.ratings }}</div>
            <div class="stat-label">收到评价</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card class="page-card">
          <template #header>
            <div class="card-header">
              <span>快捷操作</span>
            </div>
          </template>
          <el-row :gutter="12">
            <el-col :span="8" v-if="!isCoach">
              <el-button type="primary" plain class="action-btn" @click="goToCreatePlan">
                <el-icon :size="24"><Plus /></el-icon>
                <span>创建计划</span>
              </el-button>
            </el-col>
            <el-col :span="8" v-if="isCoach">
              <el-button type="primary" plain class="action-btn" @click="goToHall">
                <el-icon :size="24"><OfficeBuilding /></el-icon>
                <span>预约大厅</span>
              </el-button>
            </el-col>
            <el-col :span="8">
              <el-button type="success" plain class="action-btn" @click="goToPlans">
                <el-icon :size="24"><Calendar /></el-icon>
                <span>我的计划</span>
              </el-button>
            </el-col>
            <el-col :span="8">
              <el-button type="warning" plain class="action-btn" @click="goToBookings">
                <el-icon :size="24"><Document /></el-icon>
                <span>预约记录</span>
              </el-button>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card class="page-card">
          <template #header>
            <div class="card-header">
              <span>最近预约</span>
              <el-button type="text" @click="goToBookings">查看全部</el-button>
            </div>
          </template>
          <el-empty v-if="recentBookings.length === 0" description="暂无预约记录" />
          <el-timeline v-else>
            <el-timeline-item
              v-for="booking in recentBookings"
              :key="booking.id"
              :type="getStatusType(booking.status)"
              :timestamp="booking.booked_at"
              placement="top"
            >
              <div class="timeline-content">
                <div class="timeline-title">
                  {{ isCoach ? booking.user_name : booking.coach_name }}
                  <el-tag :type="getStatusType(booking.status)" size="small">
                    {{ getStatusText(booking.status) }}
                  </el-tag>
                </div>
                <div class="timeline-actions">
                  <el-button
                    v-if="booking.status === 'confirmed' && !isCoach"
                    type="primary"
                    link
                    @click="completeBooking(booking)"
                  >
                    结课
                  </el-button>
                  <el-button
                    v-if="booking.status === 'completed' && !booking.has_rating && !isCoach"
                    type="warning"
                    link
                    @click="openRatingDialog(booking)"
                  >
                    评价
                  </el-button>
                </div>
              </div>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="ratingDialogVisible" title="评价教练" width="500px">
      <el-form label-width="80px">
        <el-form-item label="评分">
          <el-rate v-model="ratingForm.score" :max="5" show-score />
        </el-form-item>
        <el-form-item label="评价">
          <el-input
            v-model="ratingForm.comment"
            type="textarea"
            :rows="4"
            placeholder="请输入您的评价（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ratingDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submittingRating" @click="submitRating">
          提交评价
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { api } from '@/api'

const router = useRouter()
const userStore = useUserStore()

const user = computed(() => userStore.user)
const isCoach = computed(() => userStore.isCoach)

const stats = ref({
  plans: 0,
  completed: 0,
  pending: 0,
  ratings: 0
})

const recentBookings = ref([])
const ratingDialogVisible = ref(false)
const currentBooking = ref(null)
const submittingRating = ref(false)

const ratingForm = ref({
  score: 5,
  comment: ''
})

const getStatusType = (status) => {
  const types = {
    confirmed: 'primary',
    completed: 'success',
    cancelled: 'danger',
    pending: 'warning'
  }
  return types[status] || 'info'
}

const getStatusText = (status) => {
  const texts = {
    confirmed: '已确认',
    completed: '已完成',
    cancelled: '已取消',
    pending: '待确认'
  }
  return texts[status] || status
}

const fetchData = async () => {
  try {
    const [plansRes, bookingsRes] = await Promise.all([
      api.get('/workouts/plans'),
      api.get('/bookings/my')
    ])
    
    stats.value.plans = plansRes.data.length
    stats.value.completed = bookingsRes.data.filter(b => b.status === 'completed').length
    stats.value.pending = bookingsRes.data.filter(b => b.status === 'confirmed').length
    
    try {
      const ratingsRes = await api.get('/ratings/my')
      stats.value.ratings = ratingsRes.data.length
    } catch {
      stats.value.ratings = 0
    }
    
    recentBookings.value = bookingsRes.data.slice(0, 5)
  } catch (error) {
    console.error('Failed to fetch data:', error)
  }
}

const goToCreatePlan = () => router.push('/plans')
const goToHall = () => router.push('/hall')
const goToPlans = () => router.push('/plans')
const goToBookings = () => router.push('/bookings')

const completeBooking = async (booking) => {
  try {
    await ElMessageBox.confirm('确认要结束此次预约吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await api.post(`/bookings/${booking.id}/complete`)
    ElMessage.success('预约已结束')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to complete booking:', error)
    }
  }
}

const openRatingDialog = (booking) => {
  currentBooking.value = booking
  ratingForm.value = { score: 5, comment: '' }
  ratingDialogVisible.value = true
}

const submitRating = async () => {
  if (!currentBooking.value) return
  
  submittingRating.value = true
  try {
    await api.post('/ratings', {
      booking_id: currentBooking.value.id,
      score: ratingForm.value.score,
      comment: ratingForm.value.comment
    })
    
    ElMessage.success('评价提交成功')
    ratingDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Failed to submit rating:', error)
  } finally {
    submittingRating.value = false
  }
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.stat-card {
  display: flex;
  align-items: center;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  margin-right: 16px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-btn {
  width: 100%;
  height: 80px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.action-btn span {
  margin-top: 8px;
  font-size: 14px;
}

.timeline-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.timeline-title {
  font-size: 14px;
  color: #303133;
}

.timeline-actions {
  display: flex;
  gap: 8px;
}
</style>
