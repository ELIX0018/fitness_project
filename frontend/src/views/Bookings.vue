<template>
  <div>
    <div class="page-title">我的预约</div>

    <el-card class="page-card">
      <el-table :data="bookings" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="预约ID" width="80" />
        <el-table-column label="对方信息" width="180">
          <template #default="{ row }">
            <div class="user-info">
              <el-avatar :size="32" icon="User" />
              <span>{{ isCoach ? row.user_name : row.coach_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="booked_at" label="预约时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.booked_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="completed_at" label="完成时间" width="180">
          <template #default="{ row }">
            {{ row.completed_at ? formatDateTime(row.completed_at) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="280">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 'confirmed' && !isCoach"
              type="primary"
              link
              @click="completeBooking(row)"
            >
              结课
            </el-button>
            <el-button
              v-if="row.status === 'confirmed'"
              type="danger"
              link
              @click="cancelBooking(row)"
            >
              取消预约
            </el-button>
            <el-button
              v-if="row.status === 'completed' && !row.has_rating && !isCoach"
              type="warning"
              link
              @click="openRatingDialog(row)"
            >
              评价
            </el-button>
            <el-button
              v-if="row.status === 'completed' && row.has_rating"
              type="info"
              link
              disabled
            >
              已评价
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="bookings.length === 0 && !loading" description="暂无预约记录" />
    </el-card>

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
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { api } from '@/api'

const userStore = useUserStore()

const isCoach = computed(() => userStore.isCoach)
const bookings = ref([])
const loading = ref(false)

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

const formatDateTime = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

const fetchBookings = async () => {
  loading.value = true
  try {
    const response = await api.get('/bookings/my')
    bookings.value = response.data
  } catch (error) {
    console.error('Failed to fetch bookings:', error)
  } finally {
    loading.value = false
  }
}

const completeBooking = async (booking) => {
  try {
    await ElMessageBox.confirm('确认要结束此次预约吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await api.post(`/bookings/${booking.id}/complete`)
    ElMessage.success('预约已结束')
    fetchBookings()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to complete booking:', error)
    }
  }
}

const cancelBooking = async (booking) => {
  try {
    await ElMessageBox.confirm('确定要取消此次预约吗？', '确认取消', {
      confirmButtonText: '确定',
      cancelButtonText: '再想想',
      type: 'warning'
    })
    
    await api.post(`/bookings/${booking.id}/cancel`)
    ElMessage.success('预约已取消')
    fetchBookings()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to cancel booking:', error)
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
    fetchBookings()
  } catch (error) {
    console.error('Failed to submit rating:', error)
  } finally {
    submittingRating.value = false
  }
}

onMounted(() => {
  fetchBookings()
})
</script>

<style scoped>
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
