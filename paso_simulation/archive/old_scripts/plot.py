#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mumax3 数据可视化工具 v2.1 (修复版)
修复内容：
1. 补全 main 函数中缺失的参数定义 (解决 Attribute Error)。
2. 增加列名去重逻辑 (解决 Duplicate names Error)。
3. 完善强制时间单位逻辑。
"""

import argparse
import sys
from pathlib import Path
import re
from typing import Optional, Tuple, List, Dict

import pandas as pd
import matplotlib
matplotlib.use("Agg") # 适用于无显示器环境
import matplotlib.pyplot as plt

# 设置绘图风格
try:
    plt.style.use('seaborn-v0_8-whitegrid')
except:
    plt.style.use('ggplot') # 兼容旧版 matplotlib

def _normalize(colname: str) -> str:
    return re.sub(r'[^a-z0-9]', '', str(colname).lower())

def _deduplicate_headers(headers: List[str]) -> List[str]:
    """处理表头重复问题，例如 ['mx', 'mx'] -> ['mx', 'mx.1']"""
    counts: Dict[str, int] = {}
    new_headers = []
    for h in headers:
        if h in counts:
            counts[h] += 1
            new_headers.append(f"{h}.{counts[h]}")
        else:
            counts[h] = 0
            new_headers.append(h)
    return new_headers

def _read_mumax3_table(table_path: Path) -> pd.DataFrame:
    """
    读取 Mumax3 table.txt，处理表头和分隔符。
    """
    header_line = None
    # 1. 预读取文件寻找表头行号
    with table_path.open('r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if line.startswith('#'):
                # 检查是否像表头 (含有 t (s))
                if 't (s)' in line or 'time' in line.lower():
                    header_line = line
            elif line.strip() and not line.startswith('#'):
                break
    
    if header_line is None:
        # 盲读
        return pd.read_csv(table_path, sep='\t', comment='#', header=None)

    # 解析并去重列名
    raw_cols = header_line.strip().lstrip('#').strip().split('\t')
    col_names = _deduplicate_headers([c.strip() for c in raw_cols])

    # 2. 读取数据
    try:
        df = pd.read_csv(
            table_path, 
            sep='\t', 
            comment='#', 
            names=col_names, 
            engine="c" 
        )
    except Exception:
        df = pd.read_csv(
            table_path, 
            sep='\t', 
            comment='#', 
            names=col_names, 
            engine="python"
        )

    if df.empty:
        raise ValueError("文件为空")
        
    # 去重：保留最新的时间步
    df = df.drop_duplicates(subset=[df.columns[0]], keep='last') 
    return df

def _guess_columns(df: pd.DataFrame, time_arg: Optional[str], mz_arg: Optional[str]) -> Tuple[str, str]:
    # 1. 确定时间列
    time_col = None
    if time_arg and time_arg in df.columns:
        time_col = time_arg
    else:
        # 自动寻找
        for c in df.columns:
            n = _normalize(c)
            if n == "ts" or n.startswith("time"):
                time_col = c
                break
        if time_col is None: 
            time_col = df.columns[0] # 默认第一列

    # 2. 确定 m_z 列
    mz_col = None
    if mz_arg and mz_arg in df.columns:
        mz_col = mz_arg
    else:
        # 自动寻找 mz (通常是 "mz ()" 或类似)
        candidates = [c for c in df.columns if 'mz' in _normalize(c)]
        if candidates:
            mz_col = candidates[0] 
    
    if mz_col is None:
        raise ValueError(f"未找到 m_z 列，请检查表头: {list(df.columns)}")
        
    return time_col, mz_col

def _get_time_scale(t_series, force_unit: Optional[str] = None) -> Tuple[str, float]:
    """返回 (单位字符串, 缩放因子)"""
    # 定义单位映射
    units = {
        's': 1.0,
        'ms': 1e-3,
        'us': 1e-6, 
        'µs': 1e-6,
        'ns': 1e-9,
        'ps': 1e-12
    }

    if force_unit and force_unit in units:
        return force_unit, units[force_unit]

    # 自动判断
    tmax = float(t_series.max())
    if tmax < 1e-9:      return 'ps', 1e-12
    elif tmax < 1e-6:    return 'ns', 1e-9
    elif tmax < 1e-3:    return 'µs', 1e-6
    elif tmax < 1.0:     return 'ms', 1e-3
    else:                return 's', 1.0

def process_batch(dirs: List[Path], args, output_dir: Path):
    compare_data = []

    for d in dirs:
        table_path = d / args.table_name
        if not table_path.exists():
            continue
            
        try:
            df = _read_mumax3_table(table_path)
            time_col, mz_col = _guess_columns(df, args.time_col, args.mz_col)
            
            # 抽样
            if args.every > 1:
                df = df.iloc[::args.every, :]
            
            # 提取数据
            t_data = df[time_col]
            mz_data = df[mz_col]
            
            label_name = d.name.replace('.out', '')
            
            # 单独画图模式
            if not args.compare:
                unit_name, scale = _get_time_scale(t_data, args.time_unit)
                
                plt.figure(figsize=(7, 4.5))
                plt.plot(t_data / scale, mz_data, linewidth=2, label='m_z')
                plt.xlabel(f"Time ({unit_name})")
                plt.ylabel("m_z")
                plt.title(f"Simulation: {label_name}")
                plt.grid(True, linestyle='--', alpha=0.7)
                plt.tight_layout()
                
                out_name = args.outname_template.format(name=label_name)
                save_path = output_dir / out_name
                plt.savefig(save_path, dpi=150)
                plt.close()
                print(f"[Saved] {save_path}")
            
            else:
                # 对比模式：收集数据
                compare_data.append({
                    'label': label_name,
                    't': t_data,
                    'mz': mz_data
                })
                
        except Exception as e:
            print(f"[Error] {d.name}: {e}")

    # 对比模式：最后统一画图
    if args.compare and compare_data:
        plt.figure(figsize=(10, 6))
        
        # 统一使用第一组数据或强制单位作为基准
        ref_t = compare_data[0]['t']
        unit_name, scale = _get_time_scale(ref_t, args.time_unit)
        
        for item in compare_data:
            plt.plot(item['t'] / scale, item['mz'], linewidth=2, label=item['label'])
            
        plt.xlabel(f"Time ({unit_name})")
        plt.ylabel("m_z")
        plt.title("Comparison of m_z vs Time")
        plt.grid(True, linestyle='--', alpha=0.7)
        plt.legend(bbox_to_anchor=(1.02, 1), loc='upper left', borderaxespad=0)
        plt.tight_layout()
        
        out_path = output_dir / "comparison_mz.png"
        plt.savefig(out_path, dpi=200)
        plt.close()
        print(f"\n[Saved Comparison] {out_path}")

def main():
    parser = argparse.ArgumentParser(description="Mumax3 Plotting Tool v2.1")
    
    # 核心参数
    parser.add_argument("--pattern", default="*.out", help="匹配的目录模式 (默认: *.out)")
    parser.add_argument("--table-name", default="table.txt", help="表格文件名 (默认: table.txt)")
    parser.add_argument("--output-dir", default=".", help="输出图片目录")
    
    # 绘图控制
    parser.add_argument("--compare", action="store_true", help="开启对比模式 (将所有结果画在一张图上)")
    parser.add_argument("--outname-template", default="{name}_plot.png", help="单图模式的文件名模板")
    parser.add_argument("--every", type=int, default=1, help="数据降采样倍率 (例如 10 表示每10个点取1个)")
    
    # 列名与单位 (此前缺失的部分)
    parser.add_argument("--time-col", help="手动指定时间列名 (可选)")
    parser.add_argument("--mz-col", help="手动指定mz列名 (可选)")
    parser.add_argument("--time-unit", choices=["s", "ms", "us", "µs", "ns", "ps"], help="强制时间单位")
    
    args = parser.parse_args()
    
    # 路径处理
    root = Path(".").resolve()
    dirs = sorted([p for p in root.glob(args.pattern) if p.is_dir()])
    
    if not dirs:
        print(f"当前目录下未找到匹配 '{args.pattern}' 的文件夹。")
        sys.exit(0)
        
    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(exist_ok=True)
    
    print(f"找到 {len(dirs)} 个模拟结果目录，开始处理...")
    process_batch(dirs, args, out_dir)

if __name__ == "__main__":
    main()