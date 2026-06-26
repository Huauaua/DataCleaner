<template>
  <div id="app">
    <el-container>
      <el-header>
        <div class="header-container">
          <h1>批量数据处理与可视化分析平台</h1>
          <el-menu :default-active="activeIndex" class="el-menu-demo" mode="horizontal" @select="handleSelect">
            <el-menu-item index="/">首页</el-menu-item>
            <el-menu-item index="/upload">文件上传</el-menu-item>
            <el-menu-item index="/tasks">任务管理</el-menu-item>
            <el-menu-item index="/compare">数据对比</el-menu-item>
            <el-menu-item index="/history">历史记录</el-menu-item>
          </el-menu>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
      <el-footer>
        <div class="footer-container">
          <p>© 2024 批量数据处理与可视化分析平台</p>
        </div>
      </el-footer>
    </el-container>
  </div>
</template>

<script>
export default {
  name: 'App',
  data() {
    return {
      activeIndex: '/' + this.$route.path.split('/')[1] || '/'
    }
  },
  watch: {
    $route(to) {
      this.activeIndex = '/' + to.path.split('/')[1] || '/'
    }
  },
  methods: {
    handleSelect(key, keyPath) {
      this.$router.push(key)
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background-color: #f5f7fa;
}

#app {
  min-height: 100vh;
}

.header-container {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  background-color: #409eff;
  color: white;
  padding: 0 20px;
}

.header-container h1 {
  font-size: 24px;
  font-weight: 600;
}

.footer-container {
  text-align: center;
  padding: 20px 0;
  color: #606266;
  font-size: 14px;
}

.el-container {
  min-height: 100vh;
}

.el-header {
  height: 60px !important;
  line-height: 60px !important;
  padding: 0 !important;
}

.el-footer {
  height: 60px !important;
  line-height: 60px !important;
  background-color: #f5f7fa;
  border-top: 1px solid #e4e7ed;
}

.el-main {
  padding: 20px;
}

.el-menu-demo {
  background-color: transparent;
  border-bottom: none;
}

.el-menu-item {
  color: white;
}

.el-menu-item.is-active {
  background-color: rgba(255, 255, 255, 0.2);
}

.el-menu-item:hover {
  background-color: rgba(255, 255, 255, 0.1);
}
</style>