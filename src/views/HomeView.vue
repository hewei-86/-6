<script setup>
import { ref } from 'vue'
import{useRouter} from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'
const router = useRouter()
const zt=ref(false)
const token=JSON.parse(localStorage.getItem('token'))||{name:"hewei",user_id:"1"}
const pro=ref({
  question:'',
  user_id:token.id
})
const ls=ref([])
function getls(){
  const prompt={
    uid:token.id
  }
  axios.get("/api/ls",{params:prompt}).then(res=>{
    if(res.data.code==200){
      ls.value=res.data.data||[]
    }
  })
}
getls()
function logout(){
  localStorage.removeItem('token')
  router.push('/login')
  ElMessage.success('退出登录成功')
}
function chat(){
  if(pro.question==''){
    ElMessage.error('请输入问题')
    return
  }
  zt.value=true
  let nr=pro.value.question
  ls.value.push({
        lx:'user',
        message:nr
      })
  pro.value.question=''
  let prompt={
    question:nr,
    user_id:token.id
  }
  axios.post("/api/chat",prompt).then(res=>{
    if(res.data.code==200){
      ls.value.push({
        lx:'ai',
        message:res.data.data
      })
      getls()
      zt.value=false
    }
  })
}

</script>

<template>
  <div>
    <div class="tou">
      <h3>AI课程助手手手</h3>
      <h3>用户：{{ token.name }}</h3>
      <el-button type="primary" @click="logout">退出登录</el-button>
    </div>
    <div class="zt">
      <div v-for="item in ls" :key="item.id" :class="item.lx=='user'?'user':'ai'">
        <div :class="item.lx=='user'?'users':'ais'">
          {{ item.lx=='user'?'用户':'AI' }}
        </div>
        <div class="msg">
          {{ item.message }}
        </div>
      </div>

    </div>
    <div class="tw">
      <el-input v-model="pro.question" placeholder="请输入问题"></el-input>
      <el-button type="primary" @click="chat" :disabled="zt">{{ zt?'思考中':'发送' }}</el-button>
    </div>
  </div>
</template>

<style scoped>
.msg{
  max-width: 70%;
  padding: 5px;
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
}
.user{
  padding: 10px;
  display: flex;
  flex-direction: row-reverse;
  gap: 10px;
}
.ai{
  padding: 10px;
  display: flex;
  flex-direction: row;
  gap: 10px;
}
.users{
  width: 50px;
  height: 30px;
  background-color: rgb(147, 231, 121);
  border-radius: 25px;
  line-height: 30px;
  text-align: center;
}
.ais{
  width: 50px;
  height: 30px;
  background-color: rgb(231, 147, 147);
  border-radius: 25px;
  line-height: 30px;
  text-align: center;
}
.tw{
  width: 600px;
  height: 50px;
  margin: 0 auto;
  background-color: rgb(177, 227, 229);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.zt{
  width: 600px;
  height: 450px;
  margin: 0 auto;
  background-color: rgb(213, 190, 190);
  overflow: auto;
}
.tou{
  width: 600px;
  height: 50px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 0 auto;
  background-color: rgb(172, 245, 221);
}
h3{
  margin: 0;
}
</style>
