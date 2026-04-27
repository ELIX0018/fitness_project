<template>
  <div>
    <div class="action-bar">
      <div>
        <el-button type="text" @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回计划列表
        </el-button>
        <div class="page-title">{{ planTitle }}</div>
      </div>
    </div>

    <el-card class="page-card">
      <el-table
        :data="tableData"
        border
        style="width: 100%"
        :row-class-name="tableRowClassName"
      >
        <el-table-column
          prop="timeSlot"
          label="时间段"
          width="100"
          align="center"
          fixed
        />
        <el-table-column
          v-for="day in weekDays"
          :key="day.index"
          :prop="day.prop"
          :label="day.label"
          min-width="140"
          align="center"
        >
          <template #default="{ row, column }">
            <div
              class="slot-cell"
              @click="openSlotDialog(getSlotId(row, column), day.index)"
            >
              <div v-if="getSlotContent(row, column) as any">
                <div class="slot-content">
                  <div class="slot-category">
                    <el-tag :type="getCategoryType((getSlotContent(row, column) as any)?.category_name)" size="small">
                      {{ (getSlotContent(row, column) as any)?.category_name || '未设置' }}
                    </el-tag>
                  </div>
                  <div class="slot-name">
                    {{ (getSlotContent(row, column) as any)?.workout_item_name || '点击添加锻炼' }}
                  </div>
                  <div v-if="(getSlotContent(row, column) as any)?.coach_name" class="slot-coach">
                    <el-tag type="warning" size="small">
                      教练: {{ (getSlotContent(row, column) as any)?.coach_name }}
                    </el-tag>
                  </div>
                  <div v-if="(getSlotContent(row, column) as any)?.is_published" class="slot-published">
                    <el-tag type="info" size="small">已发布</el-tag>
                  </div>
                </div>
              </div>
              <div v-else class="slot-empty">
                <el-icon><Plus /></el-icon>
                <span>添加锻炼</span>
              </div>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="slotDialogVisible" title="编辑锻炼计划" width="600px">
      <el-form label-width="100px">
        <el-form-item label="锻炼类别">
          <el-select
            v-model="slotForm.category_id"
            placeholder="请选择锻炼类别"
            style="width: 100%"
            @change="onCategoryChange"
          >
            <el-option
              v-for="cat in categories"
              :key="cat.id"
              :label="cat.name"
              :value="cat.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="锻炼项目">
          <el-select
            v-model="slotForm.workout_item_id"
            placeholder="请选择锻炼项目"
            style="width: 100%"
            :disabled="!slotForm.category_id"
          >
            <el-option
              v-for="item in currentCategoryItems"
              :key="item.id"
              :label="item.name"
              :value="item.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="时长(分钟)">
          <el-input-number v-model="slotForm.duration_minutes" :min="30" :max="240" :step="30" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="slotForm.notes"
            type="textarea"
            :rows="2"
            placeholder="请输入备注（可选）"
          />
        </el-form-item>
      </el-form>

      <el-divider>教练预约</el-divider>
      <div class="coach-section">
        <div v-if="currentSlot?.coach_name" class="assigned-coach">
          <el-alert
            :title="`当前预约教练: ${currentSlot.coach_name}`"
            type="success"
            :closable="false"
            show-icon
          >
            <template #default>
              <div v-if="currentSlot.booking_status === 'confirmed'">
                <el-button type="primary" link @click="viewCoach(currentSlot.coach_id)">
                  查看教练详情
                </el-button>
              </div>
            </template>
          </el-alert>
        </div>
        <div v-else class="coach-actions">
          <el-button type="primary" @click="openCoachSelectDialog">
            <el-icon><User /></el-icon>
            选择教练预约
          </el-button>
          <el-button
            type="warning"
            v-if="!currentSlot?.is_published"
            @click="publishSlot"
          >
            <el-icon><Share /></el-icon>
            发布到预约大厅
          </el-button>
          <el-button
            type="info"
            v-if="currentSlot?.is_published"
            disabled
          >
            <el-icon><Check /></el-icon>
            已发布
          </el-button>
        </div>
      </div>

      <el-divider v-if="hasApplications">教练申请</el-divider>
      <div v-if="applications.length > 0" class="applications-section">
        <div v-for="app in applications" :key="app.id" class="application-item">
          <div class="application-info">
            <div class="application-coach">
              <strong>{{ app.coach_name }}</strong>
              <el-tag size="small" type="info">{{ app.status === 'pending' ? '待确认' : app.status }}</el-tag>
            </div>
            <div class="application-expertise">擅长: {{ app.coach_expertise }}</div>
            <div v-if="app.message" class="application-message">留言: {{ app.message }}</div>
          </div>
          <div class="application-actions" v-if="app.status === 'pending'">
            <el-button type="primary" size="small" @click="acceptApplication(app)">
              接受
            </el-button>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="slotDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingSlot" @click="saveSlot">
          保存
        </el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="coachSelectDialogVisible" title="选择教练" width="700px">
      <el-table :data="coaches" style="width: 100%">
        <el-table-column prop="name" label="教练姓名" width="120" />
        <el-table-column prop="expertise" label="擅长领域" />
        <el-table-column prop="experience_years" label="从业年限" width="100" />
        <el-table-column prop="average_rating" label="评分" width="100">
          <template #default="{ row }">
            <el-rate v-model="row.average_rating" disabled :max="5" show-score />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" link @click="selectCoach(row)">
              预约
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '@/api'

const route = useRoute()
const router = useRouter()

const planId = computed(() => route.params.planId)

const plan = ref(null)
const slots = ref([])
const categories = ref([])
const coaches = ref([])
const applications = ref([])

const tableData = ref([])
const weekDays = [
  { index: 0, label: '周一', prop: 'day0' },
  { index: 1, label: '周二', prop: 'day1' },
  { index: 2, label: '周三', prop: 'day2' },
  { index: 3, label: '周四', prop: 'day3' },
  { index: 4, label: '周五', prop: 'day4' },
  { index: 5, label: '周六', prop: 'day5' },
  { index: 6, label: '周日', prop: 'day6' }
]

const timeSlots = ['上午', '下午', '晚上']

const slotDialogVisible = ref(false)
const currentSlotId = ref(null)
const currentDay = ref(null)
const savingSlot = ref(false)
const publishingSlot = ref(false)

const slotForm = ref({
  workout_item_id: null,
  category_id: null,
  duration_minutes: 60,
  notes: ''
})

const coachSelectDialogVisible = ref(false)
const selectedCoach = ref(null)

const planTitle = computed(() => {
  if (!plan.value) return '加载中...'
  const date = new Date(plan.value.week_start)
  const year = date.getFullYear()
  const month = date.getMonth() + 1
  const day = date.getDate()
  return `${year}年${month}月${day}日 开始的一周`
})

const currentCategoryItems = computed(() => {
  const category = categories.value.find(c => c.id === slotForm.value.category_id)
  return category?.items || []
})

const currentSlot = computed(() => {
  return slots.value.find(s => s.id === currentSlotId.value)
})

const hasApplications = computed(() => {
  return applications.value.length > 0
})

const getCategoryType = (categoryName) => {
  const types = {
    '有氧': 'success',
    '无氧': 'primary',
    '健美': 'warning'
  }
  return types[categoryName] || 'info'
}

const getSlotId = (row, column) => {
  const dayIndex = parseInt(column.property.replace('day', ''))
  const timeSlot = row.timeSlot
  const slot = slots.value.find(
    s => s.day_of_week === dayIndex && s.time_slot === timeSlot
  )
  return slot?.id
}

const getSlotContent = (row, column) => {
  const dayIndex = parseInt(column.property.replace('day', ''))
  const timeSlot = row.timeSlot
  return slots.value.find(
    s => s.day_of_week === dayIndex && s.time_slot === timeSlot
  )
}

const tableRowClassName = ({ rowIndex }) => {
  if (rowIndex === 0) return 'morning-row'
  if (rowIndex === 1) return 'afternoon-row'
  return 'evening-row'
}

const buildTableData = () => {
  tableData.value = timeSlots.map(timeSlot => ({
    timeSlot,
    day0: null,
    day1: null,
    day2: null,
    day3: null,
    day4: null,
    day5: null,
    day6: null
  }))
}

const fetchData = async () => {
  try {
    const [planRes, categoriesRes, coachesRes] = await Promise.all([
      api.get(`/workouts/plans/${planId.value}`),
      api.get('/workouts/categories'),
      api.get('/users/coaches')
    ])
    
    plan.value = planRes.data
    slots.value = planRes.data.slots || []
    categories.value = categoriesRes.data
    coaches.value = coachesRes.data
    
    buildTableData()
  } catch (error) {
    console.error('Failed to fetch data:', error)
  }
}

const fetchApplications = async () => {
  if (!currentSlotId.value) return
  
  try {
    const response = await api.get(`/workouts/slots/${currentSlotId.value}/applications`)
    applications.value = response.data
  } catch (error) {
    applications.value = []
  }
}

const openSlotDialog = async (slotId, dayIndex) => {
  if (!slotId) return
  
  currentSlotId.value = slotId
  currentDay.value = dayIndex
  
  const slot = slots.value.find(s => s.id === slotId)
  if (slot) {
    const category = categories.value.find(c => c.name === slot.category_name)
    slotForm.value = {
      workout_item_id: slot.workout_item_id,
      category_id: category?.id || null,
      duration_minutes: slot.duration_minutes || 60,
      notes: slot.notes || ''
    }
  } else {
    slotForm.value = {
      workout_item_id: null,
      category_id: null,
      duration_minutes: 60,
      notes: ''
    }
  }
  
  await fetchApplications()
  slotDialogVisible.value = true
}

const onCategoryChange = () => {
  slotForm.value.workout_item_id = null
}

const saveSlot = async () => {
  if (!currentSlotId.value) return
  
  savingSlot.value = true
  try {
    await api.put(`/workouts/slots/${currentSlotId.value}`, {
      workout_item_id: slotForm.value.workout_item_id,
      duration_minutes: slotForm.value.duration_minutes,
      notes: slotForm.value.notes
    })
    
    ElMessage.success('保存成功')
    slotDialogVisible.value = false
    fetchData()
  } catch (error) {
    console.error('Failed to save slot:', error)
  } finally {
    savingSlot.value = false
  }
}

const publishSlot = async () => {
  if (!currentSlotId.value) return
  
  if (!slotForm.value.workout_item_id) {
    ElMessage.warning('请先选择锻炼项目')
    return
  }
  
  try {
    await ElMessageBox.confirm('发布后教练可以在预约大厅看到并申请陪练，确认发布吗？', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    publishingSlot.value = true
    await api.post(`/workouts/slots/${currentSlotId.value}/publish`)
    
    ElMessage.success('已发布到预约大厅')
    slotDialogVisible.value = false
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to publish slot:', error)
    }
  } finally {
    publishingSlot.value = false
  }
}

const openCoachSelectDialog = () => {
  coachSelectDialogVisible.value = true
}

const selectCoach = async (coach) => {
  try {
    await ElMessageBox.confirm(`确定要预约教练 ${coach.name} 吗？`, '确认预约', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await api.post('/bookings', {
      slot_id: currentSlotId.value,
      coach_id: coach.id
    })
    
    ElMessage.success('预约成功')
    coachSelectDialogVisible.value = false
    slotDialogVisible.value = false
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to book coach:', error)
    }
  }
}

const acceptApplication = async (application) => {
  try {
    await ElMessageBox.confirm(`确定要接受教练 ${application.coach_name} 的申请吗？`, '确认', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'info'
    })
    
    await api.post(`/workouts/applications/${application.id}/accept`)
    
    ElMessage.success('已接受申请')
    slotDialogVisible.value = false
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to accept application:', error)
    }
  }
}

const viewCoach = (coachId) => {
  router.push(`/coaches/${coachId}`)
}

const goBack = () => {
  router.push('/plans')
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.slot-cell {
  min-height: 80px;
  padding: 8px;
  cursor: pointer;
  transition: background-color 0.3s;
  border-radius: 4px;
}

.slot-cell:hover {
  background-color: #ecf5ff;
}

.slot-content {
  text-align: left;
}

.slot-category {
  margin-bottom: 4px;
}

.slot-name {
  font-size: 13px;
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.slot-coach {
  margin-bottom: 4px;
}

.slot-published {
  margin-bottom: 4px;
}

.slot-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 60px;
  color: #909399;
  font-size: 12px;
}

.slot-empty .el-icon {
  font-size: 20px;
  margin-bottom: 4px;
}

.coach-section {
  margin-bottom: 16px;
}

.assigned-coach {
  margin-bottom: 12px;
}

.coach-actions {
  display: flex;
  gap: 12px;
}

.applications-section {
  max-height: 200px;
  overflow-y: auto;
}

.application-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
  margin-bottom: 8px;
}

.application-coach {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.application-expertise {
  font-size: 13px;
  color: #606266;
  margin-bottom: 4px;
}

.application-message {
  font-size: 12px;
  color: #909399;
}
</style>
