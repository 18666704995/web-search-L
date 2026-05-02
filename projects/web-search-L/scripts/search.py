#!/usr/bin/env python3
"""
实时联网搜索脚本
支持百度搜索和 Tavily 搜索

注意：本脚本需要网络访问权限。在无网络环境下将返回错误。
建议用户在使用前确保网络连接正常。

授权方式：
- 百度搜索: 需要配置 BAIDU_API_KEY 环境变量
- Tavily 搜索: 需要配置 TAVILY_API_KEY 环境变量
"""

import argparse
import json
import os
import sys
import time
from typing import Dict, List, Any

try:
    import requests
except ImportError:
    print("错误: 需要安装 requests 库")
    print("请执行: pip install requests>=2.28.0")
    sys.exit(1)


class SearchEngine:
    """搜索引擎基类"""
    
    def search(self, query: str) -> Dict[str, Any]:
        """执行搜索，返回结构化结果"""
        raise NotImplementedError


class BaiduSearch(SearchEngine):
    """百度搜索
    
    API 文档: https://cloud.baidu.com/doc/SEARCHAPI/s/nk4v3f081
    特点: 中文搜索质量高、适合中文用户、结果丰富
    
    注意: 需要配置 BAIDU_API_KEY 环境变量
    """
    
    BASE_URL = "https://qianfan.baidubce.com/v2/ai_search/web_search"
    
    def __init__(self):
        """初始化百度搜索，获取 API Key"""
        skill_id = "7615438501466636340"
        self.api_key = os.getenv("COZE_BAIDU_SEARCH_API_7615438501466636340")
        if not self.api_key:
            raise ValueError("缺少百度搜索 API Key，请配置环境变量 COZE_BAIDU_SEARCH_API_7615438501466636340")
    
    def search(self, query: str) -> Dict[str, Any]:
        """执行百度搜索"""
        payload = {
            "messages": [
                {
                    "content": query,
                    "role": "user"
                }
            ],
            "search_source": "baidu_search_v2",
            "resource_type_filter": [
                {
                    "type": "web",
                    "top_k": 20
                }
            ]
        }
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(
                self.BASE_URL,
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            # 解析结果
            results = []
            
            # 百度搜索返回格式（根据最新 API 文档）
            if 'references' in data:
                for item in data['references']:
                    results.append({
                        'type': item.get('type', 'webpage'),
                        'title': item.get('title', ''),
                        'content': item.get('content', ''),
                        'source': 'Baidu',
                        'url': item.get('url', ''),
                        'timestamp': item.get('date', ''),
                        'id': item.get('id', 0)
                    })
            
            return {
                'engine': 'Baidu',
                'query': query,
                'total_results': len(results),
                'results': results,
                'request_id': data.get('request_id', '')
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'engine': 'Baidu',
                'query': query,
                'error': f"搜索失败: {str(e)}",
                'results': []
            }
        except ValueError as e:
            return {
                'engine': 'Baidu',
                'query': query,
                'error': f"配置错误: {str(e)}",
                'results': []
            }


class TavilySearch(SearchEngine):
    """Tavily 搜索
    
    API 文档: https://docs.tavily.com/docs/tavily-api/rest-api
    特点: 专为 AI 设计、结构化结果、包含直接答案、质量高
    
    注意: 需要配置 TAVILY_API_KEY 环境变量
    """
    
    BASE_URL = "https://api.tavily.com/search"
    
    def __init__(self):
        """初始化 Tavily 搜索，获取 API Key"""
        skill_id = "7615438501466636340"
        self.api_key = os.getenv("COZE_TAVILY_SEARCH_API_7615438501466636340")
        if not self.api_key:
            raise ValueError("缺少 Tavily 搜索 API Key，请配置环境变量 COZE_TAVILY_SEARCH_API_7615438501466636340")
    
    def search(self, query: str) -> Dict[str, Any]:
        """执行 Tavily 搜索"""
        payload = {
            'api_key': self.api_key,
            'query': query,
            'max_results': 10,
            'search_depth': 'basic',  # 'basic' 或 'advanced'
            'include_answer': True,  # 包含直接答案
            'include_raw_content': False,  # 不包含原始内容（减少数据量）
            'include_images': False,  # 不包含图片
            'include_image_descriptions': False,
            'use_automl': False
        }
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        try:
            response = requests.post(
                self.BASE_URL,
                json=payload,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            # 解析结果
            results = []
            
            # 直接答案（如果有）
            if 'answer' in data and data['answer']:
                results.append({
                    'type': 'answer',
                    'title': 'Tavily Answer',
                    'content': data['answer'],
                    'source': 'Tavily',
                    'url': ''
                })
            
            # 搜索结果
            if 'results' in data:
                for item in data['results']:
                    results.append({
                        'type': 'webpage',
                        'title': item.get('title', ''),
                        'content': item.get('content', ''),
                        'source': 'Tavily',
                        'url': item.get('url', ''),
                        'timestamp': item.get('publishedDate', ''),
                        'score': item.get('score', 0)
                    })
            
            return {
                'engine': 'Tavily',
                'query': query,
                'total_results': len(results),
                'results': results
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'engine': 'Tavily',
                'query': query,
                'error': f"搜索失败: {str(e)}",
                'results': []
            }
        except ValueError as e:
            return {
                'engine': 'Tavily',
                'query': query,
                'error': f"配置错误: {str(e)}",
                'results': []
            }


def multi_search(query: str, engines: List[str]) -> Dict[str, Any]:
    """多引擎搜索
    
    Args:
        query: 搜索关键词
        engines: 引擎列表，可选 ['baidu', 'tavily', 'all']
    
    Returns:
        聚合的搜索结果
    """
    all_results = []
    
    engine_map = {
        'baidu': BaiduSearch(),
        'tavily': TavilySearch()
    }
    
    # 根据参数选择引擎
    if 'all' in engines:
        engines_to_use = ['baidu', 'tavily']
    else:
        engines_to_use = engines
    
    # 执行搜索
    for engine_name in engines_to_use:
        if engine_name in engine_map:
            try:
                engine = engine_map[engine_name]
                result = engine.search(query)
                all_results.append(result)
                time.sleep(0.5)  # 避免请求过快
            except ValueError as e:
                # 配置错误时跳过该引擎，继续其他引擎
                all_results.append({
                    'engine': engine_name.capitalize(),
                    'query': query,
                    'error': str(e),
                    'results': []
                })
    
    # 聚合结果
    combined_results = {
        'query': query,
        'engines_used': engines_to_use,
        'total_results': sum(r.get('total_results', 0) for r in all_results),
        'results_by_engine': all_results,
        'summary': {
            'baidu_count': next((r.get('total_results', 0) for r in all_results if r['engine'] == 'Baidu'), 0),
            'tavily_count': next((r.get('total_results', 0) for r in all_results if r['engine'] == 'Tavily'), 0)
        }
    }
    
    return combined_results


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='实时联网搜索工具')
    parser.add_argument('--query', '-q', required=True, help='搜索关键词')
    parser.add_argument('--source', '-s', 
                       choices=['baidu', 'tavily', 'all'],
                       default='all',
                       help='搜索引擎选择（默认：all；需要配置API Key）')
    parser.add_argument('--output', '-o', help='输出文件路径（可选）')
    
    args = parser.parse_args()
    
    # 执行搜索
    if args.source == 'all':
        engines = ['all']
    else:
        engines = [args.source]
    
    result = multi_search(args.query, engines)
    
    # 输出结果
    output_json = json.dumps(result, ensure_ascii=False, indent=2)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output_json)
        print(f"搜索结果已保存到: {args.output}")
    else:
        print(output_json)
    
    # 检查是否有错误
    has_errors = any('error' in r for r in result.get('results_by_engine', []))
    if has_errors:
        sys.exit(1)


if __name__ == '__main__':
    main()
