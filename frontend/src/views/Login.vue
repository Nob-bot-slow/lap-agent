<template>
  <div class="login-container">
    <div class="login-box">
      <h1 style="font-size: 28px">实验室预约系统</h1>
      <div style="margin-top: 5px; margin-bottom: 30px">基于Ai-agent智能预约系统</div>
      <el-form ref="formRef" :rules="rules" :model="form" label-width="auto" style="width: 100%">
        <el-form-item prop="username" label="账号">
          <el-input size="large" v-model="form.username" placeholder="请输入账号" />
        </el-form-item>
        <el-form-item prop="password" label="密码">
          <el-input
            size="large"
            type="password"
            v-model="form.password"
            placeholder="请输入密码"
            show-password
          />
        </el-form-item>
        <div>
          <el-button
            size="large"
            type="primary"
            style="width: 100%"
            @click="login"
            :loading="loadingvalue"
            >登 录</el-button
          >
        </div>
        <div style="text-align: right; margin-top: 20px">
          还没有账号？请
          <router-link style="color: var(--el-color-primary)" to="/register">注册</router-link>
        </div>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import router from '@/router'
import { ElMessage } from 'element-plus'
import { reactive, ref } from 'vue'
import { loginApi } from '@/api/auth.js'
import { useUser } from '@/utils/user.js'
const { saveLoginData } = useUser()

const formRef = ref()

const form = reactive({
  username: '',
  password: ''
})
const loadingvalue = ref(false)
const rules = {
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const login = async () => {
  const valid = await formRef.value.validate().catch(() => false)
  if(!valid) return
  loadingvalue.value = true
  try {
    const res = await loginApi(form)

    if (res.code === 200) {
      saveLoginData(res.data)
      ElMessage.success('登录成功')
      router.push('/manager/home')
    }
  } catch (e) {
  } finally {
    loadingvalue.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
}
.login-box {
  width: 380px;
  border-radius: 8px;
  box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1);
  padding: 30px;
  text-align: center;
  background-color: white;
}
</style>
