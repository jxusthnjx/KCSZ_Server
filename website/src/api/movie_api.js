import { Service } from "@/services/service";
//根据id查询movie表电影，新闻详情
export function getmoviebyid(data){
    return Service.post("movie/getmoviebyid",data)
}
//根据创建时间查询movie表已审核的列表，分页查询，按创建时间降序排序
export function getmovielistsbycreatedate(data){
    return Service.post("movie/getmovielistsbycreatedate", data)
}

//根据关键字查询movie表的电影列表
export function searchformovietitle(data){
    return Service.post("movie/searchformovietitle",data)
}

//添加电影
export function addmovie(data){
    return Service.post("movie/addmovie",data)
}

//上传图片
export function uploadimage(data){
    return Service.post("movie/uploadimage",data)
}

//上传电影文件
export function uploadmovie(data){
    return Service.post("movie/uploadmovie",data)
}

//查询未审核的电影（思政部 Ideological 角色，分页查询）
export function getunreviewmoviesbyIdeological(data){
    return Service.post("movie/getunreviewmoviesbyIdeological",data)
}

//根据id审核电影：flag=true审核通过，flag=false删除电影记录及视频、海报文件
export function reviewmovie(data){
    return Service.post("movie/reviewmovie",data)
}
