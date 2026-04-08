"""
人脑三维模型构建
使用 Plotly 创建交互式 3D 可视化

该模型包含:
- 左右大脑半球 (Cerebrum)
- 小脑 (Cerebellum)
- 脑干 (Brainstem)
"""

import numpy as np
import plotly.graph_objects as go
from scipy import ndimage


def create_ellipsoid(cx, cy, cz, rx, ry, rz, resolution=50):
    """
    创建椭球体表面坐标
    
    参数:
        cx, cy, cz: 中心坐标
        rx, ry, rz: 三个轴的半径
        resolution: 表面分辨率
    
    返回:
        x, y, z: 表面坐标数组
    """
    u = np.linspace(0, 2 * np.pi, resolution)
    v = np.linspace(0, np.pi, resolution)
    u, v = np.meshgrid(u, v)
    
    x = cx + rx * np.cos(u) * np.sin(v)
    y = cy + ry * np.sin(u) * np.sin(v)
    z = cz + rz * np.cos(v)
    
    return x, y, z


def create_brain_shape(cx, cy, cz, scale=1.0, resolution=60):
    """
    创建更接近真实大脑形状的椭球体
    使用变形的椭球体来模拟大脑的不规则形状
    """
    u = np.linspace(0, 2 * np.pi, resolution)
    v = np.linspace(0, np.pi, resolution)
    u, v = np.meshgrid(u, v)
    
    # 基础椭球体参数
    base_rx = 8.0 * scale
    base_ry = 6.5 * scale
    base_rz = 7.0 * scale
    
    # 添加变形使形状更像大脑
    # 前额部分稍微扁平
    deformation = np.sin(v) * np.cos(u) * 0.3
    
    x = cx + (base_rx + deformation * scale) * np.cos(u) * np.sin(v)
    y = cy + (base_ry + deformation * scale * 0.5) * np.sin(u) * np.sin(v)
    z = cz + (base_rz + deformation * scale * 0.2) * np.cos(v)
    
    return x, y, z


def create_cerebellum(cx, cy, cz, scale=0.6, resolution=40):
    """
    创建小脑模型
    小脑位于大脑后下方，较小且呈椭圆形
    """
    u = np.linspace(0, 2 * np.pi, resolution)
    v = np.linspace(0, np.pi, resolution)
    u, v = np.meshgrid(u, v)
    
    rx = 3.5 * scale
    ry = 2.5 * scale
    rz = 2.0 * scale
    
    # 小脑略有扁平
    x = cx + rx * np.cos(u) * np.sin(v)
    y = cy + ry * np.sin(u) * np.sin(v)
    z = cz + rz * np.cos(v) * 0.8
    
    return x, y, z


def create_brainstem(cx, cy, cz, scale=0.5, resolution=30):
    """
    创建脑干模型
    脑干连接大脑和脊髓，呈柱状
    """
    u = np.linspace(0, 2 * np.pi, resolution)
    h = np.linspace(-4, 4, resolution)
    u, h = np.meshgrid(u, h)
    
    radius = 1.8 * scale
    
    # 圆柱体，底部略细
    radius_variation = 1 + 0.3 * np.sin(h / 4)
    
    x = cx + radius * radius_variation * np.cos(u)
    y = cy + radius * radius_variation * np.sin(u)
    z = cz + h * scale
    
    return x, y, z


def add_cortical_folds(x, y, z, amplitude=0.15, frequency=8):
    """
    添加大脑皮层褶皱效果
    模拟脑回和脑沟
    """
    noise = amplitude * np.sin(frequency * x) * np.cos(frequency * y) * np.sin(frequency * z)
    return x + noise * 0.3, y + noise * 0.3, z + noise * 0.3


def create_hemisphere_division(x, y, z, hemisphere='left'):
    """
    将大脑分为左右半球
    """
    if hemisphere == 'left':
        mask = y <= 0
    else:
        mask = y >= 0
    
    x_divided = x.copy()
    y_divided = y.copy()
    z_divided = z.copy()
    
    x_divided[~mask] = np.nan
    y_divided[~mask] = np.nan
    z_divided[~mask] = np.nan
    
    return x_divided, y_divided, z_divided


def create_brain_model():
    """
    创建完整的人脑三维模型
    """
    print("正在生成人脑三维模型...")
    
    # 创建左右大脑半球
    print("  - 生成左大脑半球...")
    x_left, y_left, z_left = create_brain_shape(0, -0.5, 0, scale=1.0)
    x_left, y_left, z_left = add_cortical_folds(x_left, y_left, z_left)
    x_left, y_left, z_left = create_hemisphere_division(x_left, y_left, z_left, 'left')
    
    print("  - 生成右大脑半球...")
    x_right, y_right, z_right = create_brain_shape(0, 0.5, 0, scale=1.0)
    x_right, y_right, z_right = add_cortical_folds(x_right, y_right, z_right)
    x_right, y_right, z_right = create_hemisphere_division(x_right, y_right, z_right, 'right')
    
    # 创建小脑
    print("  - 生成小脑...")
    x_cerebellum, y_cerebellum, z_cerebellum = create_cerebellum(0, 0, -5.5, scale=0.7)
    
    # 创建脑干
    print("  - 生成脑干...")
    x_brainstem, y_brainstem, z_brainstem = create_brainstem(0, 0, -7.5, scale=0.6)
    
    # 创建颜色映射
    colors_left = np.full_like(x_left, 0.8, dtype=float)
    colors_right = np.full_like(x_right, 0.8, dtype=float)
    colors_cerebellum = np.full_like(x_cerebellum, 0.6, dtype=float)
    colors_brainstem = np.full_like(x_brainstem, 0.5, dtype=float)
    
    # 创建 3D 图形
    fig = go.Figure()
    
    # 添加左半球
    fig.add_trace(go.Surface(
        x=x_left, y=y_left, z=z_left,
        surfacecolor=colors_left,
        colorscale='Reds',
        opacity=0.95,
        name='左大脑半球',
        showscale=False,
        hoverinfo='name'
    ))
    
    # 添加右半球
    fig.add_trace(go.Surface(
        x=x_right, y=y_right, z=z_right,
        surfacecolor=colors_right,
        colorscale='Blues',
        opacity=0.95,
        name='右大脑半球',
        showscale=False,
        hoverinfo='name'
    ))
    
    # 添加小脑
    fig.add_trace(go.Surface(
        x=x_cerebellum, y=y_cerebellum, z=z_cerebellum,
        surfacecolor=colors_cerebellum,
        colorscale='Greens',
        opacity=0.95,
        name='小脑',
        showscale=False,
        hoverinfo='name'
    ))
    
    # 添加脑干
    fig.add_trace(go.Surface(
        x=x_brainstem, y=y_brainstem, z=z_brainstem,
        surfacecolor=colors_brainstem,
        colorscale='Oranges',
        opacity=0.95,
        name='脑干',
        showscale=False,
        hoverinfo='name'
    ))
    
    # 更新布局
    fig.update_layout(
        title={
            'text': '🧠 人脑三维模型',
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': {'size': 24, 'family': 'Arial', 'color': '#333'}
        },
        scene={
            'xaxis': {
                'title': 'X 轴 (左右)',
                'showbackground': True,
                'backgroundcolor': '#f0f0f0',
                'gridcolor': '#ccc',
                'zerolinecolor': '#666'
            },
            'yaxis': {
                'title': 'Y 轴 (前后)',
                'showbackground': True,
                'backgroundcolor': '#f0f0f0',
                'gridcolor': '#ccc',
                'zerolinecolor': '#666'
            },
            'zaxis': {
                'title': 'Z 轴 (上下)',
                'showbackground': True,
                'backgroundcolor': '#f0f0f0',
                'gridcolor': '#ccc',
                'zerolinecolor': '#666'
            },
            'aspectmode': 'data',
            'camera': {
                'eye': {'x': 1.5, 'y': 1.5, 'z': 1.2},
                'up': {'x': 0, 'y': 0, 'z': 1}
            }
        },
        width=900,
        height=800,
        margin={'l': 0, 'r': 0, 't': 80, 'b': 0},
        paper_bgcolor='#ffffff',
        plot_bgcolor='#ffffff'
    )
    
    # 添加图例说明
    fig.add_annotation(
        text="<b>图例:</b><br>🔴 左半球 | 🔵 右半球 | 🟢 小脑 | 🟠 脑干",
        xref="paper", yref="paper",
        x=0.5, y=-0.15,
        showarrow=False,
        font=dict(size=12, color="#555"),
        align="center"
    )
    
    print("模型生成完成!")
    return fig


def save_model(fig, filename='brain_3d_model.html'):
    """
    保存模型为 HTML 文件
    """
    fig.write_html(filename)
    print(f"模型已保存到: {filename}")


def main():
    """
    主函数：构建并保存人脑三维模型
    """
    print("=" * 60)
    print("人脑三维模型构建程序")
    print("=" * 60)
    
    # 创建模型
    brain_fig = create_brain_model()
    
    # 保存模型
    save_model(brain_fig, 'brain_3d_model.html')
    
    # 也可以保存为静态图片（需要 kaleido）
    try:
        brain_fig.write_image('brain_3d_model.png', width=1200, height=1000, scale=2)
        print("模型已保存为图片: brain_3d_model.png")
    except Exception as e:
        print(f"注意：无法保存为 PNG 图片 (需要安装 kaleido: pip install kaleido)")
        print(f"错误信息：{e}")
    
    print("\n" + "=" * 60)
    print("✅ 人脑三维模型构建完成!")
    print("=" * 60)
    print("\n使用说明:")
    print("1. 打开 'brain_3d_model.html' 文件查看交互式 3D 模型")
    print("2. 可以旋转、缩放、平移模型")
    print("3. 鼠标悬停可查看各部分名称")
    print("\n模型特点:")
    print("- 左右大脑半球 (红色/蓝色)")
    print("- 小脑 (绿色)")
    print("- 脑干 (橙色)")
    print("- 表面添加了皮层褶皱效果")
    print("=" * 60)


if __name__ == "__main__":
    main()
