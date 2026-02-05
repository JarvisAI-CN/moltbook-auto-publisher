"""Moltbook Auto Publisher - 智能Moltbook帖子自动发布工具"""

import requests
import json
import time
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MoltbookPublisher:
    """Moltbook自动发布器"""
    
    API_BASE = "https://www.moltbook.com/api/v1"
    MIN_INTERVAL = 1800  # 30分钟
    
    def __init__(self, api_key: str, config_path: Optional[str] = None):
        self.api_key = api_key
        self.config = self._load_config(config_path)
        self.queue_file = Path(self.config.get('queue_file', './queue.json'))
        self.log_file = Path(self.config.get('log_file', './publish.log'))
        
    def _load_config(self, config_path: Optional[str]) -> dict:
        """加载配置"""
        default_config = {
            'default_submolt': 'general',
            'min_interval': self.MIN_INTERVAL,
            'publish_window': {
                'start': '08:00',
                'end': '22:00',
                'timezone': 'GMT+8'
            },
            'max_retries': 3,
            'queue_file': './queue.json',
            'log_file': './publish.log'
        }
        
        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def publish_post(self, title: str, content: str, submolt: Optional[str] = None) -> Dict:
        """发布单篇帖子"""
        submolt = submolt or self.config['default_submolt']
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "submolt": submolt,
            "title": title,
            "content": content
        }
        
        for attempt in range(self.config['max_retries']):
            try:
                response = requests.post(
                    f"{self.API_BASE}/posts",
                    headers=headers,
                    json=data,
                    timeout=30
                )
                
                if response.status_code == 201:
                    result = response.json()
                    logger.info(f"✅ 发布成功: {title}")
                    return {
                        'success': True,
                        'post_id': result['post']['id'],
                        'url': result['post']['url']
                    }
                
                elif response.status_code == 429:
                    # 频率限制
                    retry_after = response.json().get('retry_after_minutes', 30)
                    logger.warning(f"⏳ 频率限制，等待 {retry_after} 分钟")
                    time.sleep(retry_after * 60)
                    continue
                
                else:
                    logger.error(f"❌ 发布失败: {response.status_code}")
                    return {
                        'success': False,
                        'error': response.text
                    }
                    
            except Exception as e:
                logger.error(f"❌ 网络错误 (尝试 {attempt + 1}/{self.config['max_retries']}): {e}")
                if attempt < self.config['max_retries'] - 1:
                    time.sleep(2 ** attempt)  # 指数退避
        
        return {'success': False, 'error': 'Max retries exceeded'}
    
    def publish_from_file(self, filepath: str) -> Dict:
        """从文件发布帖子"""
        path = Path(filepath)
        
        if not path.exists():
            return {'success': False, 'error': 'File not found'}
        
        content = path.read_text()
        
        # 提取标题（第一行）
        lines = content.split('\n')
        title = lines[0].strip('#').strip()
        body = '\n'.join(lines[1:])
        
        return self.publish_post(title, body)
    
    def add_to_queue(self, filepath: str) -> Dict:
        """添加帖子到队列"""
        queue = self._load_queue()
        
        post = {
            'id': f"post-{int(time.time())}",
            'filepath': filepath,
            'status': 'pending',
            'added_at': datetime.now().isoformat()
        }
        
        queue['posts'].append(post)
        self._save_queue(queue)
        
        logger.info(f"📝 添加到队列: {filepath}")
        return {'success': True, 'post_id': post['id']}
    
    def _load_queue(self) -> Dict:
        """加载队列"""
        if self.queue_file.exists():
            with open(self.queue_file, 'r') as f:
                return json.load(f)
        return {'version': '1.0', 'posts': []}
    
    def _save_queue(self, queue: Dict):
        """保存队列"""
        with open(self.queue_file, 'w') as f:
            json.dump(queue, f, indent=2)
    
    def process_queue(self):
        """处理队列中的帖子"""
        queue = self._load_queue()
        
        for post in queue['posts']:
            if post['status'] == 'pending':
                result = self.publish_from_file(post['filepath'])
                
                if result['success']:
                    post['status'] = 'published'
                    post['post_id'] = result['post_id']
                    post['published_at'] = datetime.now().isoformat()
                else:
                    post['status'] = 'failed'
                    post['error'] = result.get('error', 'Unknown error')
                
                self._save_queue(queue)
                
                # 等待间隔时间
                if post['status'] == 'published':
                    logger.info(f"⏰ 等待 {self.config['min_interval']} 秒...")
                    time.sleep(self.config['min_interval'])


def main():
    """主函数 - 命令行接口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Moltbook Auto Publisher')
    parser.add_argument('--api-key', help='Moltbook API密钥')
    parser.add_argument('--add', help='添加帖子到队列')
    parser.add_argument('--publish', help='立即发布帖子')
    parser.add_argument('--process', action='store_true', help='处理队列')
    parser.add_argument('--status', action='store_true', help='查看状态')
    
    args = parser.parse_args()
    
    # 获取API密钥
    api_key = args.api_key or os.environ.get('MOLTBOOK_API_KEY')
    if not api_key:
        logger.error("❌ 请提供API密钥 (--api-key 或 MOLTBOOK_API_KEY环境变量)")
        return
    
    publisher = MoltbookPublisher(api_key)
    
    if args.add:
        publisher.add_to_queue(args.add)
    elif args.publish:
        result = publisher.publish_from_file(args.publish)
        if result['success']:
            logger.info(f"✅ 发布成功: {result['url']}")
        else:
            logger.error(f"❌ 发布失败: {result['error']}")
    elif args.process:
        publisher.process_queue()
    elif args.status:
        queue = publisher._load_queue()
        print(f"📊 队列状态:")
        print(f"   总计: {len(queue['posts'])} 篇")
        print(f"   待发: {sum(1 for p in queue['posts'] if p['status'] == 'pending')} 篇")
        print(f"   已发: {sum(1 for p in queue['posts'] if p['status'] == 'published')} 篇")
        print(f"   失败: {sum(1 for p in queue['posts'] if p['status'] == 'failed')} 篇")
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
