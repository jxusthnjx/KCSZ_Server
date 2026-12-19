import { Service } from "@/services/service";
//添加新闻
export function addnews(data){
    return Service.post("manage/addnews",data)
}
//根据id删除新闻
export function deletearticlebyid(data){
    return Service.post("manage/deletearticlebyid",data)
}
//根据部门查询未审核的新闻（分页查询）
export function getunreviewnewsbydepartment(data){
    return Service.post("manage/getunreviewnewsbydepartment",data)
}

//根据id审核素材
export function reviewarticle(data){
    return Service.post("manage/reviewarticle",data)
}
//上传图片
export function uploadimage(file){
    return Service.post("manage/uploadimage",file)
}
//上传视频
export function uploadvideo(file){
    return Service.post("manage/uploadvideo",file)
}
//根据id查询未审核的记录，预览素材
export function getnewsbyid_audit(data){
    return Service.post("manage/getnewsbyid_audit",data)
}
//根据id更新素材
export function updatearticlebyid(data){
    return Service.post("manage/updatearticlebyid",data)
}

//获取审核记录
export function getreviewrecords(params){
    return Service.get("manage/getreviewrecords", { params })
}

//获取操作记录
export function getoperation_records(params){
    return Service.get("manage/getoperation_records", { params })
}

//获取党办驳回的素材
export function getpartyrejectnews(params){
    return Service.get("manage/getpartyrejectnews", { params })
}

//重置党办审核状态
export function resetpartyreview(data){
    return Service.post("manage/resetpartyreview",data)
}

//获取系统日志
export function getsystemlog(){
    return Service.get("manage/getsystemlog")
}

//获取首页专题关键词
export function getindexsection(){
    return Service.get("manage/getindexsection")
}

//设置首页专题关键词
export function setindexsectiontitle(data){
    return Service.post("manage/setindexsectiontitle",data)
}

//设置首页专题图片
export function setindexsectionimage(data){
    return Service.post("manage/setindexsectionimage",data)
}

//获取在线投稿功能状态（公开）
export function getsubmissionstatus(){
    return Service.get("manage/getsubmissionstatus")
}

//设置在线投稿功能状态（仅思政部）
export function setsubmissionstatus(data){
    return Service.post("manage/setsubmissionstatus",data)
}
