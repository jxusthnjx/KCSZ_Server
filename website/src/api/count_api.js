import { Service } from "@/services/service";

//获取所有已审核素材数量
export function getallcount(){
    return Service.get("/counts/getallcount")
}

//取各部门未审核的素材数量,系部管理员
export function getcountbydepartment_notreviewer(){
    return Service.get("counts/getcountbydepartment_notreviewer")
}

//各部门审核通过的素材数量,系部管理员
export function getcountbydepartment_reviewer(){
    return Service.get("counts/getcountbydepartment_reviewer")
}

//思政办未审核的素材数量,思政办
export function getcountbyideological_notreviewer(){
    return Service.get("counts/getcountbyideological_notreviewer")
}

//思政办审核通过的素材数量,思政办
export function getcountbyideological_reviewer(){
    return Service.get("counts/getcountbyideological_reviewer")
}

//取党办未审核的素材数量,党办
export function getcountbyparty_notreviewer(){
    return Service.get("counts/getcountbyparty_notreviewer")
}

//党办审核通过的素材数量,党办
export function getcountbyparty_reviewer(){
    return Service.get("counts/getcountbyparty_reviewer")
}

//取一级分类新闻数量
export function getcountbytypeone(){
    return Service.get("counts/getcountbytypeone")
}

//取二级分类新闻数量
export function getcountbytypetwo(){
    return Service.get("counts/getcountbytypetwo")
}

//取三级分类新闻数量
export function getcountbytypethree(){
    return Service.get("counts/getcountbytypethree")
}

//获取视频素材数量
export function getvideo_count(){
    return Service.get("counts/getvideo_count")
}


//获取浏览量
export function get_view_count(){
    return Service.get("counts/get_view_count")
}

//获取素材一级分类分组统计
export function get_typeone_count(){
    return Service.get("counts/get_typeone_count")
}

//获取素材二级分类分组统计
export function get_typetwo_count(){
    return Service.get("counts/get_typetwo_count")
}

//获取部门素材数量分组统计
export function get_department_count(){
    return Service.get("counts/get_department_count")
}

//添加浏览记录
export function addviewrecord(data){
    return Service.post("counts/addviewrecord", data)
}

//获取今天新增素材数量
export function getnews_today(){
    return Service.get("counts/getnews_today")
}

//获取部门未审核素材数量分组统计
export function get_department_notreview_group(){
    return Service.get("counts/get_department_notreview_group")
}

//获取二级分类分组统计，用于在大屏中展示图表
export function get_typetwo_group_count(){
    return Service.get("counts/get_typetwo_group_count")
}
