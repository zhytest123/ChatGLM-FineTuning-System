// src/store/index.ts
import { createStore } from 'vuex';
import axios from 'axios'; // 确保 Axios 已经被导入

interface State {
  userToken: string;
}

const store = createStore<State>({
  state() {
    return {
      userToken: ''
    };
  },
  mutations: {
    setUserToken(state, token: string) {
      state.userToken = token;
      // 设置 Axios 的授权头部
      axios.defaults.headers.common['Authorization'] = `Token ${token}`;
    }
  },
  actions: {
    loginUser({ commit }, token: string) {
      commit('setUserToken', token);
    }
  },
  
  // ...其他属性
});

export default store;
