import { defineStore } from 'pinia'

export const predataStore = defineStore('predata', {
    state: () => {
        return {
            data: {
                title: '', // 素材标题
                articlekey: [], // 素材关键词
                applicablemajors: '', // 适用专业
                video_url: '', // 视频URL
                contents: '', // 素材内容
                typeone: '', // 一级分类
                typetwo: '', // 二级分类
                typethree: '', // 三级分类
                author: '', // 作者
                source: '', // 来源
                department: '', // 所属部门
            }
        }
    },
    actions: {
        setData(data) {
            this.data = data
        }
    }
})