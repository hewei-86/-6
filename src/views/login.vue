<script setup>
import axios from 'axios';
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
const router = useRouter()
const form=ref({
  username:'',
  password:''
})
function login(){
  const prompt={
    username:form.value.username,
    password:String(form.value.password)
  }
  axios.post("/api/login",prompt).then(res=>{
    if(res.data.code==200){
        ElMessage.success('登录成功')
        localStorage.setItem('token',JSON.stringify(res.data.data))
        router.push('/')
    }else{
        ElMessage.error('登录失败')
    }
  })
}
</script>

<template>
  <div>
    <div class="log">
        <h1>登录</h1>
        <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
            <el-form-item label="用户名" prop="username">
                <el-input v-model="form.username" placeholder="请输入用户名"></el-input>
            </el-form-item>
            <el-form-item label="密码" prop="password">
                <el-input v-model="form.password" placeholder="请输入密码" type="password"></el-input>
            </el-form-item>
            <el-form-item>
                <el-button type="primary" @click="login">登录</el-button>
            </el-form-item>
        </el-form>
    </div>
  </div>
</template>

<style scoped>
.log{
    width: 300px;
    margin: 0 auto;
}
h1{
    text-align: center;
}
</style>