import { Service } from "@/services/service";
//添加用户
export function adduser(data){
    return Service.post("user/adduser",data)
}
//改用户密码
export function changepassword(data){
    return Service.post("user/changepassword",data)
}
//删除用户
export function deluser(data){
    return Service.delete("user/deluser", { data: data })
}
//取验证码,无权限
export function getcaptcha(){
    return Service.get("user/getcaptcha")
}
//查询用户列表
export function getuserlist(data){
    return Service.get("user/getuserlist",data)
}
//获取用户信息
export function getuserinfo(){
    return Service.get("user/getuserinfo")
}
//取用户角色
export function getuserscope(){
    return Service.get("user/getuserscope")
}
//户登录,无权限
export function  login(data){
    return Service.post("user/login",data)
}

//检查验证码
export function checkcaptcha(data){
    return Service.post("user/checkcaptcha",data)
}
