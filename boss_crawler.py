import requests
import pandas as pd
import time
import json
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import os
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Boss直聘API配置
BASE_URL = "https://www.zhipin.com/wapi/zpgeek/search/joblist.json"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Referer": "https://www.zhipin.com/"
}

# 爬取职位信息
def crawl_job_data():
    logging.info("开始爬取Boss直聘职位信息...")
    jobs = []
    page = 1
    max_pages = 10  # 限制爬取页数，避免被封IP
    
    while page <= max_pages:
        try:
            params = {
                "query": "Python",  # 可以根据需要修改关键词
                "city": "101010100",  # 北京的城市代码
                "page": page,
                "ka": f"page-{page}"
            }
            
            response = requests.get(BASE_URL, headers=HEADERS, params=params, timeout=10)
            response.raise_for_status()  # 检查请求是否成功
            
            logging.info(f"请求第 {page} 页成功，状态码: {response.status_code}")
            
            # 打印响应内容的前1000个字符，帮助调试
            logging.debug(f"响应内容: {response.text[:1000]}...")
            
            data = response.json()
            job_list = data.get("zpData", {}).get("jobList", [])
            
            if not job_list:
                logging.info("没有更多职位，停止爬取")
                break  # 没有更多职位，停止爬取
            
            for job in job_list:
                job_info = {
                    "职位名称": job.get("jobName", ""),
                    "公司名称": job.get("companyName", ""),
                    "地点": job.get("cityName", "") + job.get("district", ""),
                    "薪资": job.get("salary", ""),
                    "经验要求": job.get("experienceName", ""),
                    "学历要求": job.get("educationName", ""),
                    "技术栈": ",".join(job.get("skillTags", [])),
                    "职位描述": job.get("jobDesc", ""),
                    "发布时间": job.get("publishTime", "")
                }
                jobs.append(job_info)
            
            logging.info(f"已爬取第 {page} 页，共 {len(jobs)} 个职位")
            page += 1
            time.sleep(2)  # 添加延迟，避免被封IP
            
        except requests.exceptions.RequestException as e:
            logging.error(f"爬取第 {page} 页时网络请求出错: {e}")
            time.sleep(5)  # 出错时延迟更长时间
            continue
        except json.JSONDecodeError as e:
            logging.error(f"爬取第 {page} 页时解析JSON出错: {e}")
            logging.error(f"响应内容: {response.text}")
            time.sleep(5)
            continue
        except Exception as e:
            logging.error(f"爬取第 {page} 页时发生未知错误: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(5)
            continue
    
    logging.info(f"爬取完成，共获取 {len(jobs)} 个职位信息")
    return jobs

# 更新CSV文件
def update_csv(job_data):
    logging.info("更新job_data_cleaned.csv文件...")
    
    # 创建DataFrame
    df = pd.DataFrame(job_data)
    
    # 定义CSV文件路径
    csv_path = "job_data_cleaned.csv"
    
    # 如果文件存在，读取现有数据并合并
    if os.path.exists(csv_path):
        existing_df = pd.read_csv(csv_path)
        # 合并数据，去重
        combined_df = pd.concat([existing_df, df]).drop_duplicates(subset=["职位名称", "公司名称", "地点"])
    else:
        combined_df = df
    
    # 保存到CSV文件
    combined_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
    logging.info(f"文件更新完成，共 {len(combined_df)} 条记录")

# 定时任务执行函数
def scheduled_job():
    logging.info("定时任务开始执行...")
    job_data = crawl_job_data()
    if job_data:
        update_csv(job_data)
    logging.info("定时任务执行完成...")

# 主函数
def main():
    # 创建调度器
    scheduler = BlockingScheduler(timezone="Asia/Shanghai")
    
    # 添加定时任务：每天北京时间晚上12点执行
    scheduler.add_job(
        func=scheduled_job,
        trigger=CronTrigger(hour=20, minute=22),
        id="daily_job_crawl",
        name="Daily Job Crawl from Boss Zhipin",
        replace_existing=True
    )
    
    logging.info("定时爬虫已启动，每天北京时间20:22开始爬取Boss直聘职位信息...")
    logging.info("按 Ctrl+C 停止程序")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logging.info("程序已停止")

if __name__ == "__main__":
    main()