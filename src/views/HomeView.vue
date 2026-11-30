<script setup>
import axios from 'axios'
import { ref } from 'vue'
const ls = ref([])
const question = ref('')
const zt=ref(false)
function chat(){
  ls.value.push({
    nr:question.value,
    lx:"user"
  })
  let nr=question.value
  question.value=''
  zt.value=true
  const prompt={
    question:nr
  }
  axios.post("/api/chat",prompt).then(res=>{
    if(res.data.code==200){
      ls.value.push({
        nr:res.data.date,
        lx:"ai"
      })
      zt.value=false
    }
  })

}
</script>

<template>
  <div>
    <div class="title">
      <h3>智能RAG检索助手</h3>
    </div>
    <div class="chat-box">
      <div v-for="item in ls" :key="item.nr" :class="item.lx=='user'?'user':'ai'">
        <div :class="item.lx=='user'?'users':'ais'">
          {{item.lx=='user'?'用户':'助手'}}
        </div>
        <div class="nr">
          {{item.nr}}
        </div>
      </div>
    </div>
    <div class="input">
      <el-input type="text" v-model="question" placeholder="请输入问题"></el-input>
      <el-button @click="chat" :disabled="zt">{{ zt?'思考中...':'发送' }}</el-button>
    </div>
  </div>
</template>
<style scoped>
.nr{
  max-width: 70%;
  padding: 5px;
  background-color: rgb(255, 255, 255);
  border-radius: 5px;
}
.user{
  padding: 5px;
  display: flex;
  gap: 5px;
  flex-direction: row-reverse;
}
.ai{
  padding: 5px;
  display: flex;
  gap: 5px;
}
.users{
  width: 50px;
  height: 30px;
  text-align: center;
  border-radius: 5px;
  background-color: rgb(145, 193, 236);
}
.ais{
  width: 50px;
  height: 30px;
  text-align: center;
  border-radius: 5px;
  background-color: rgb(158, 236, 145);
}
.input{
   width: 600px;
  height: 50px;
  line-height: 50px;
  margin: 0 auto;
  background-color: rgb(103, 214, 190);
  text-align: center;
  display: flex;
  gap: 5px;
  align-items: center;
}
.title{
  width: 600px;
  height: 50px;
  line-height: 50px;
  margin: 0 auto;
  background-color: rgb(153, 214, 103);
  text-align: center;
}
.chat-box{
  width: 600px;
  height: 500px;
  margin: 0 auto;
  background-color: rgb(255, 237, 211);
}
</style>
