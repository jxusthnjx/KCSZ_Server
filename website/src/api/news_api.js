import { Service } from "@/services/service";
//根据id查询article表已审核的记录，新闻详情
export function getnewsbyid(data){
    return Service.post("news/getnewsbyid",data)
}
//根据创建时间查询article表已审核的列表，10条记录,按创建时间降序排序
export function getnewslistsbycreatedate(){
    return Service.get("news/getnewslistsbycreatedate")
}
//根据随机查询article表已审核的列表，10条记录
export function getnewslistsbyrandom(data){
    return Service.post("news/getnewslistsbyrandom",data)
}
//根据类型查询article表已审核的列表，新闻列表（分页查询）
export function getnewslistsbytype(data){
    return Service.post("news/getnewslistsbytype",data)
}
//根据浏览量查询article表已审核的列表，10条记录,按浏览量降序排序
export function getnewslistsbyviewcount(){
    return Service.get("news/getnewslistsbyviewcount")
}

//根据文章关键词查询article表已审核的列表，n条记录
export function getnewslistsbyarticlekey(data){
    return Service.post("news/getnewslistsbyarticlekey",data)
}
// 首页专题批量查询：一次请求返回多个关键词各自的列表
export function getnewslistsbyarticlekeys(data){
    return Service.post("news/getnewslistsbyarticlekeys",data)
}
//获取所有已审核的素材，分页查询
export function getallreviewnews(data){
    return Service.post("news/getallreviewnews",data)
}

export function searchfortitle(data){
    return Service.post("news/searchfortitle",data)
}
