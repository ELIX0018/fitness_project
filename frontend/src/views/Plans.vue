<template>
  <div>
    <div class="action-bar">
      <div class="page-title">我的锻炼计划</div>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        创建新计划
      </el-button>
    </div>

    <el-card v-if="plans.length === 0" class="page-card">
      <el-empty description="暂无锻炼计划，点击上方按钮创建" />
    </el-card>

    <el-row :gutter="20" v-else>
      <el-col :span="8" v-for="plan in plans" :key="plan.id">
        <el-card class="plan-card" shadow="hover">
          <template #header>
            <div class="plan-header">
              <span class="plan-date">{{ formatDate(plan.week_start) }}</span>
              <el-tag :type="plan.status === 'draft' ? 'info' : 'success'">
                {{ plan.status === 'draft' ? '草稿' : '已发布' }}
              </el-tag>
            </div>
          </template>
          <div class="plan-actions">
            <el-button type="primary" plain @click="viewPlan(plan.id)">
              查看详情
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-dialog v-model="createDialogVisible" title="创建锻炼计划" width="400px">
      <el-form label-width="80px">
        <el-form-item label="开始日期">
          <el-date-picker
            v-model="newPlanDate"
            type="date"
            placeholder="选择周开始日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            :disabled-date="disabledDate"
            style="width: 100%"
          />
          <div class="date-hint">
            <el-icon><InfoFilled /></el-icon>
            选择任意日期，将自动以该周的周一作为开始日期
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creatingPlan" @click="createPlan">
          创建
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const router = useRouter()

const plans = ref([])
const createDialogVisible = ref(false)
const newPlanDate = ref(null)
const creatingPlan = ref(false)

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = date.getMonth() + 1
  const day = date.getDate()
  return `${year}年${month}月${day}日 开始的一周`
}

const disabledDate = (time) => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return time.getTime() < today.getTime()
}

const fetchPlans = async () => {
  try {
    const response = await api.get('/workouts/plans')
    plans.value = response.data.sort((a, b) => 
      new Date(b.week_start) - new Date(a.week_start)
    )
  } catch (error) {
    console.error('Failed to fetch plans:', error)
  }
}

const openCreateDialog = () => {
  const today = new Date()
  const dayOfWeek = today.getDay()
  const monday = new Date(today)
  monday.setDate(today.getDate() - (dayOfWeek === 0 ? 6 : dayOfWeek - 1))
  newPlanDate.value = monday.toISOString().split('T')[0]
  createDialogVisible.value = true
}

const createPlan = async () => {
  if (!newPlanDate.value) {
    ElMessage.warning('请选择日期')
    return
  }

  creatingPlan.value = true
  try {
    const selectedDate = new Date(newPlanDate.value)
    const dayOfWeek = selectedDate.getDay()
    const monday = new Date(selectedDate)
    monday.setDate(selectedDate.getDate() - (dayOfWeek === 0 ? 6 : dayOfWeek - 1))
    const weekStart = monday.toISOString().split('T')[0]

    const response = await api.post('/workouts/plans', {
      week_start: weekStart
    })
    
    ElMessage.success('计划创建成功')
    createDialogVisible.value = false
    router.push(`/plans/${response.data.id}`)
  } catch (error) {
    console.error('Failed to create plan:', error)
  } finally {
    creatingPlan.value = false
  }
}

const viewPlan = (planId) => {
  router.push(`/plans/${planId}`)
}

onMounted(() => {
  fetchPlans()
})
</script>

<style scoped>
.plan-card {
  margin-bottom: 20px;
}

.plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.plan-date {
  font-weight: 600;
  color: #303133;
}

.plan-actions {
  display: flex;
  justify-content: center;
}

.date-hint {
  font-size: 12px;
  color: #909399;
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 4px;
}
</style>
