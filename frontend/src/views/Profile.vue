<template>
  <div>
    <div class="page-title">个人中心</div>

    <el-card class="page-card">
      <el-form
        ref="formRef"
        :model="form"
        :rules="rules"
        label-width="100px"
        style="max-width: 600px"
      >
        <el-form-item label="用户名">
          <el-input v-model="form.username" disabled />
        </el-form-item>
        <el-form-item label="用户角色">
          <el-tag :type="isCoach ? 'warning' : 'primary'" size="large">
            {{ isCoach ? '教练' : '健身者' }}
          </el-tag>
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="form.email" />
        </el-form-item>
        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" />
        </el-form-item>

        <template v-if="isCoach">
          <el-divider>教练信息</el-divider>
          <el-form-item label="擅长领域" prop="expertise">
            <el-input
              v-model="form.expertise"
              type="textarea"
              :rows="3"
            />
          </el-form-item>
          <el-form-item label="个人简介" prop="bio">
            <el-input
              v-model="form.bio"
              type="textarea"
              :rows="3"
            />
          </el-form-item>
          <el-form-item label="从业年限" prop="experience_years">
            <el-input-number
              v-model="form.experience_years"
              :min="0"
              :max="50"
            />
          </el-form-item>
          <el-form-item label="平均评分">
            <el-rate v-model="coachRating" disabled :max="5" show-score />
            <span style="margin-left: 8px; color: #909399">
              (共 {{ coachRatingCount }} 条评价)
            </span>
          </el-form-item>
        </template>

        <el-form-item>
          <el-button type="primary" :loading="saving" @click="saveProfile">
            保存修改
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { api } from '@/api'

const userStore = useUserStore()

const formRef = ref(null)
const saving = ref(false)
const isCoach = computed(() => userStore.isCoach)
const coachRating = computed(() => userStore.user?.coach_profile?.average_rating || 0)
const coachRatingCount = computed(() => userStore.user?.coach_profile?.rating_count || 0)

const form = reactive({
  username: '',
  name: '',
  email: '',
  phone: '',
  expertise: '',
  bio: '',
  experience_years: 0
})

const rules = {
  name: [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  expertise: [
    { required: isCoach.value, message: '请填写擅长领域', trigger: 'blur' }
  ]
}

const loadUserInfo = () => {
  const user = userStore.user
  if (user) {
    form.username = user.username || ''
    form.name = user.name || ''
    form.email = user.email || ''
    form.phone = user.phone || ''
    
    if (user.coach_profile) {
      form.expertise = user.coach_profile.expertise || ''
      form.bio = user.coach_profile.bio || ''
      form.experience_years = user.coach_profile.experience_years || 0
    }
  }
}

const saveProfile = async () => {
  if (!formRef.value) return
  
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  
  saving.value = true
  try {
    const updateData = {
      name: form.name,
      email: form.email,
      phone: form.phone
    }
    
    if (isCoach.value) {
      updateData.expertise = form.expertise
      updateData.bio = form.bio
      updateData.experience_years = form.experience_years
    }
    
    await api.put('/users/profile', updateData)
    await userStore.fetchProfile()
    
    ElMessage.success('保存成功')
  } catch (error) {
    console.error('Failed to save profile:', error)
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadUserInfo()
})
</script>
