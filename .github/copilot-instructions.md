<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->

# 桌面日历小部件项目指南

这是一个Python桌面日历小部件项目，具有以下特点：

## 项目结构
- `main.py` - 主程序文件，包含完整的桌面日历应用
- `requirements.txt` - Python依赖包列表
- `README.md` - 项目说明文档

## 技术栈
- **GUI框架**: tkinter (Python标准库)
- **Windows集成**: win32gui (pywin32包)
- **数据存储**: JSON文件
- **日历功能**: Python calendar模块

## 代码风格指南
- 使用中文注释和文档字符串
- 遵循PEP 8代码规范
- 类名使用大驼峰命名法
- 函数和变量使用小写下划线命名法
- 优先使用类型注解（如果添加新功能）

## 功能模块
1. **DesktopCalendar类** - 主应用窗口
2. **TodoDialog类** - 待办事项管理对话框
3. **桌面集成功能** - Windows API调用
4. **数据持久化** - JSON文件读写
5. **用户界面** - tkinter组件布局

## 开发注意事项
- 保持桌面级别显示功能的兼容性
- 确保数据文件的安全读写
- 维护界面的响应性和美观度
- 考虑不同Windows版本的兼容性

## 扩展建议
- 添加主题自定义功能
- 实现提醒和通知
- 支持待办事项分类
- 添加数据导出功能
- 实现键盘快捷键操作
