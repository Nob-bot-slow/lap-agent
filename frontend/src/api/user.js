import request from '@/utils/request.js'

/**
 * 获取当前用户信息
 * @param data
 * @returns {*}
 */
export function getUserInfo() {
  return request({
    url: '/api/userdetail/me',
    method: 'get',
  })
}


/**
 * 修改当前登录用户的个人信息
 * @param data
 * @returns {*}
 */
export function updateUserInfo(data) {
  return request({
    url: '/api/userdetail/me',
    method: 'put',
    data
  })
}


/**
 * 修改当前登录用户的个人密码
 * @param data
 * @returns {*}
 */
export function updatePasswordApi(data) {
  return request({
    url: '/api/userdetail/password',
    method: 'put',
    data
  })
}

/**
 * 获取用户分页列表
 * @param data
 * @returns {*}
 */
export function getUserPageList(params) {
  return request({
    url: '/api/userdetail/list',
    method: 'get',
    params
  })
}

/**
 * 新增用户
 * @param data
 * @returns {*}
 */
export function createUserApi(data) {
  return request({
    url: '/api/userdetail',
    method: 'post',
    data
  })
}

/**
 * 更新用户
 * @param data
 * @returns {*}
 */
export function updateUserApi(userId, data) {
  return request({
    url: `/api/userdetail/${userId}`,
    method: 'put',
    data
  })
}

/**
 * 删除用户
 * @param data
 * @returns {*}
 */
export function deleteUserApi(userId) {
  return request({
    url: `/api/userdetail/${userId}`,
    method: 'delete'
  })
}
