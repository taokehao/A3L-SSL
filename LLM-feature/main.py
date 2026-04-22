from GPTClient.client import Client
from GPTClient.workflow import Workflow
import logging
import csv

def setup_logger(log_file='process.log'):
    """
    配置日志系统，只需调用一次
    """
    # 创建一个 logger
    logger = logging.getLogger('my_process')
    logger.setLevel(logging.INFO)

    # 防止重复添加 handler 导致日志重复打印
    if not logger.handlers:
        # 创建文件 handler，用来写入文件
        # mode='a' 表示追加模式 (Append)，不会覆盖旧文件
        fh = logging.FileHandler(log_file, mode='a', encoding='utf-8')
        fh.setLevel(logging.INFO)

        # 创建控制台 handler，用来在屏幕上打印 (可选)
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)

        # 定义输出格式：时间 - 级别 - 消息
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)

        # 给 logger 添加 handler
        logger.addHandler(fh)
        logger.addHandler(ch)

    return logger


def main(gpt_client: Client, input_file, output_file, log_path):
    logger = setup_logger(log_path)
    print("开始任务...\n")

    with open(input_file, mode='r', encoding='utf-8') as csvfile, \
            open(output_file, mode='w', encoding='utf-8', newline='') as outfile:
        csv_reader = csv.reader(csvfile)
        csv_writer = csv.writer(outfile)

        # 循环读取每一行
        for i, row in enumerate(csv_reader):
            logger.info(f"第 {i + 1} 次迭代")
            workflow = Workflow(
                formula=str(row[0]),
                space_group=str(row[1]),
                client=gpt_client
            )
            answer, json_data = workflow.run()
            logger.info(answer)
            feature = [float(json_data["Performance_Score"]), float(json_data["Process_Sensitivity"]), float(json_data["Self_Confidence"])]
            csv_writer.writerow(feature)

if __name__ == "__main__":
    gpt_client = Client(
        api_key="You can place your API key here.",
        endpoint='http://localhost/v1/chat-messages',
        retry=10,
        wait_time=10,
        mask='Your are a professor in material science.'
    )

    input_file = '../Cluster/output/formulas.csv'
    output_file = '../Cluster/feature.csv'
    log_path = '../Cluster/log_file.log'
    main(gpt_client, input_file, output_file, log_path)
