<template>
  <div>
    <div class="page-title">教练列表</div>
    
    <el-card v-if="coaches.length === 0" class="page-card">
      <el-empty description="暂无教练信息" />
    </el-card>

    <el-row :gutter="20" v-else>
      <el-col :span="8" v-for="coach in coaches" :key="coach.id">
        <el-card class="coach-card" shadow="hover">
          <div class="coach-header">
            <el-avatar :size="64" icon="UserFilled" />
            <div class="coach-info">
              <div class="coach-name">{{ coach.name }}</div>
              <div class="coach-rating">
                <el-rate v-model="coach.average_rating" disabled :max="5" show-score text-color="#ff9900" />
                <span class="rating-count">({{ coach.rating_count }}条评价)</span>
              </div>
            </div>
          </div>
          <el-divider />
          <div class="coach-details">
            <div class="detail-item">
              <el-icon><Medal /></el-icon>
              <span class="detail-label">擅长领域:</span>
              <span class="detail-value">{{ coach.expertise }}</span>
            </div>
            <div v-if="coach.bio" class="detail-item">
              <el-icon><Document /></el-icon>
              <span class="detail-label">简介:</span>
              <span class="detail-value">{{ coach.bio }}</span>
            </div>
            <div class="detail-item">
              <el-icon><Clock /></el-icon>
              <span class="detail-label">从业年限:</span>
              <span class="detail-value">{{ coach.experience_years }}年</span>
            </div>
          </div>
          <div class="coach-actions">
            <el-button type="primary" @click="viewCoach(coach.id)">
              查看详情
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '@/api'

const router = useRouter()

const coaches = ref([])

const fetchCoaches = async () => {
  try {
    const response = await api.get('/users/coaches')
    coaches.value = response.data
  } catch (error) {
    console.error('Failed to fetch coaches:', error)
  }
}

const viewCoach = (coachId) => {
  router.push(`/coaches/${coachId}`)
}

onMounted(() => {
  fetchCoaches()
})
</script>

<style scoped>
.coach-card {
  margin-bottom: 20px;
}

.coach-header {
  display: flex;
  align-items: center;
}

.coach-info {
  margin-left: 16px;
}

.coach-name {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.coach-rating {
  display: flex;
  align-items: center;
}

.rating-count {
  font-size: 12px;
  color: #909399;
  margin-left: 8px;
}

.coach-details {
  margin-bottom: 16px;
}

.detail-item {
  display: flex;
  align-items: flex-start;
  margin-bottom: 8px;
  font-size: 14px;
}

.detail-item .el-icon {
  margin-right: 8px;
  color: #409eff;
  margin-top: 2px;
}

.detail-label {
  color: #909399;
  margin-right: 8px;
}

.detail-value {
  color: #303133;
  flex: 1;
}

.coach-actions {
  display: flex;
  justify-content: center;
}
</style>
