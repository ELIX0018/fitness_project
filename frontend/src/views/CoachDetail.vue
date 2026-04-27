<template>
  <div>
    <div class="action-bar">
      <div>
        <el-button type="text" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回教练列表
        </el-button>
      </div>
    </div>

    <el-card class="page-card" v-loading="loading">
      <template v-if="coach">
        <div class="coach-profile">
          <div class="coach-avatar">
            <el-avatar :size="100" icon="UserFilled" />
          </div>
          <div class="coach-main-info">
            <h2 class="coach-name">{{ coach.name }}</h2>
            <div class="coach-rating">
              <el-rate v-model="coach.average_rating" disabled :max="5" show-score text-color="#ff9900" />
              <span class="rating-count">{{ coach.rating_count }} 条评价</span>
            </div>
            <div class="coach-expertise">
              <el-tag type="primary" size="large">
                <el-icon><Medal /></el-icon>
                {{ coach.expertise }}
              </el-tag>
            </div>
            <div class="coach-experience">
              <el-icon><Clock /></el-icon>
              从业年限: {{ coach.experience_years }} 年
            </div>
          </div>
        </div>

        <el-divider />

        <div v-if="coach.bio" class="coach-bio">
          <h3>个人简介</h3>
          <p>{{ coach.bio }}</p>
        </div>
      </template>
    </el-card>

    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <span>用户评价</span>
          <span class="rating-summary">
            平均评分: <strong>{{ coach?.average_rating || 0 }}</strong> 分 (共 {{ coach?.rating_count || 0 }} 条)
          </span>
        </div>
      </template>

      <el-empty v-if="ratings.length === 0" description="暂无评价" />

      <div v-else class="ratings-list">
        <div v-for="rating in ratings" :key="rating.id" class="rating-item">
          <div class="rating-header">
            <div class="rater-info">
              <el-avatar :size="32" icon="User" />
              <span class="rater-name">{{ rating.rater_name }}</span>
            </div>
            <div class="rating-info">
              <el-rate v-model="rating.score" disabled :max="5" />
              <span class="rating-date">{{ formatDate(rating.created_at) }}</span>
            </div>
          </div>
          <div v-if="rating.comment" class="rating-comment">
            {{ rating.comment }}
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/api'

const route = useRoute()
const router = useRouter()

const coachId = computed(() => route.params.coachId)

const loading = ref(false)
const coach = ref(null)
const ratings = ref([])

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

const fetchCoachDetail = async () => {
  loading.value = true
  try {
    const [coachRes, ratingsRes] = await Promise.all([
      api.get(`/users/coaches/${coachId.value}`),
      api.get(`/ratings/coach/${coachId.value}`)
    ])
    
    coach.value = coachRes.data
    ratings.value = ratingsRes.data.ratings || []
  } catch (error) {
    console.error('Failed to fetch coach detail:', error)
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.push('/coaches')
}

onMounted(() => {
  fetchCoachDetail()
})
</script>

<style scoped>
.coach-profile {
  display: flex;
  align-items: flex-start;
}

.coach-avatar {
  margin-right: 24px;
}

.coach-main-info {
  flex: 1;
}

.coach-name {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
}

.coach-rating {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.rating-count {
  font-size: 14px;
  color: #909399;
  margin-left: 8px;
}

.coach-expertise {
  margin-bottom: 12px;
}

.coach-experience {
  font-size: 14px;
  color: #606266;
  display: flex;
  align-items: center;
  gap: 4px;
}

.coach-bio h3 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 12px 0;
}

.coach-bio p {
  font-size: 14px;
  color: #606266;
  line-height: 1.8;
  margin: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.rating-summary {
  font-size: 14px;
  color: #909399;
}

.rating-summary strong {
  color: #ff9900;
  font-size: 16px;
}

.ratings-list {
  max-height: 400px;
  overflow-y: auto;
}

.rating-item {
  padding: 16px;
  border-bottom: 1px solid #ebeef5;
}

.rating-item:last-child {
  border-bottom: none;
}

.rating-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.rater-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rater-name {
  font-weight: 500;
  color: #303133;
}

.rating-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.rating-date {
  font-size: 12px;
  color: #909399;
}

.rating-comment {
  font-size: 14px;
  color: #606266;
  line-height: 1.6;
  padding-left: 40px;
}
</style>
