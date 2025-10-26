// API基础URL
const API_BASE = window.location.origin;

// 全局状态
let selectedFile = null;
let novels = [];
let tasks = [];
let selectedNovelId = null;
let taskPollingIntervals = {};

// DOM元素
const fileInput = document.getElementById('file-input');
const fileUploadArea = document.getElementById('file-upload-area');
const fileInfo = document.getElementById('file-info');
const fileName = document.getElementById('file-name');
const fileSize = document.getElementById('file-size');
const novelTitle = document.getElementById('novel-title');
const novelAuthor = document.getElementById('novel-author');
const uploadBtn = document.getElementById('upload-btn');
const novelsList = document.getElementById('novels-list');
const selectNovel = document.getElementById('select-novel');
const mangaStyle = document.getElementById('manga-style');
const panelsCount = document.getElementById('panels-count');
const generateBtn = document.getElementById('generate-btn');
const tasksList = document.getElementById('tasks-list');
const mangaPreview = document.getElementById('manga-preview');
const loadingOverlay = document.getElementById('loading-overlay');
const toast = document.getElementById('toast');

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    loadNovels();
    loadTasks();
});

// 初始化事件监听器
function initEventListeners() {
    // 文件选择
    fileInput.addEventListener('change', handleFileSelect);
    
    // 拖拽上传
    fileUploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        fileUploadArea.classList.add('dragover');
    });
    
    fileUploadArea.addEventListener('dragleave', () => {
        fileUploadArea.classList.remove('dragover');
    });
    
    fileUploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        fileUploadArea.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });
    
    // 点击上传区域
    fileUploadArea.addEventListener('click', () => {
        fileInput.click();
    });
    
    // 上传按钮
    uploadBtn.addEventListener('click', uploadNovel);
    
    // 生成按钮
    generateBtn.addEventListener('click', generateManga);
    
    // 小说选择
    selectNovel.addEventListener('change', (e) => {
        selectedNovelId = e.target.value;
        generateBtn.disabled = !selectedNovelId;
    });
}

// 处理文件选择
function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

// 处理文件
function handleFile(file) {
    // 检查文件类型
    const allowedTypes = ['.txt', '.docx', '.pdf'];
    const fileExt = '.' + file.name.split('.').pop().toLowerCase();
    
    if (!allowedTypes.includes(fileExt)) {
        showToast('请上传 TXT、DOCX 或 PDF 格式的文件', 'error');
        return;
    }
    
    // 检查文件大小 (50MB)
    if (file.size > 50 * 1024 * 1024) {
        showToast('文件大小不能超过 50MB', 'error');
        return;
    }
    
    selectedFile = file;
    
    // 显示文件信息
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.style.display = 'block';
    
    // 启用上传按钮
    uploadBtn.disabled = false;
    
    // 自动填充标题（去掉扩展名）
    if (!novelTitle.value) {
        novelTitle.value = file.name.replace(/\.[^/.]+$/, '');
    }
}

// 上传小说
async function uploadNovel() {
    if (!selectedFile) {
        showToast('请先选择文件', 'error');
        return;
    }
    
    const title = novelTitle.value.trim();
    const author = novelAuthor.value.trim();
    
    if (!title) {
        showToast('请输入小说标题', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('title', title);
    formData.append('author', author || '未知作者');
    
    showLoading('上传中...');
    
    try {
        const response = await fetch(`${API_BASE}/api/upload-novel`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('小说上传成功！', 'success');
            
            // 重置表单
            selectedFile = null;
            fileInput.value = '';
            fileInfo.style.display = 'none';
            novelTitle.value = '';
            novelAuthor.value = '';
            uploadBtn.disabled = true;
            
            // 刷新列表
            await loadNovels();
        } else {
            showToast(data.message || '上传失败', 'error');
        }
    } catch (error) {
        console.error('上传失败:', error);
        showToast('上传失败：' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// 加载小说列表
async function loadNovels() {
    try {
        const response = await fetch(`${API_BASE}/api/novels`);
        const data = await response.json();
        
        if (data.success) {
            novels = data.novels || [];
            renderNovelsList();
            updateNovelSelect();
        }
    } catch (error) {
        console.error('加载小说列表失败:', error);
    }
}

// 渲染小说列表
function renderNovelsList() {
    if (novels.length === 0) {
        novelsList.innerHTML = '<p class="empty-message">暂无小说</p>';
        return;
    }
    
    novelsList.innerHTML = novels.map(novel => `
        <div class="novel-item">
            <div class="novel-info">
                <h3>${escapeHtml(novel.title)}</h3>
                <p>作者: ${escapeHtml(novel.author)} | 字数: ${novel.text_length || 0}</p>
            </div>
            <div class="novel-actions">
                <button class="btn btn-danger" onclick="deleteNovel('${novel.novel_id}')">删除</button>
            </div>
        </div>
    `).join('');
}

// 更新小说选择下拉框
function updateNovelSelect() {
    if (novels.length === 0) {
        selectNovel.innerHTML = '<option value="">请先上传小说</option>';
        generateBtn.disabled = true;
        return;
    }
    
    selectNovel.innerHTML = '<option value="">选择小说</option>' + 
        novels.map(novel => `
            <option value="${novel.novel_id}">${escapeHtml(novel.title)}</option>
        `).join('');
}

// 删除小说
async function deleteNovel(novelId) {
    if (!confirm('确定要删除这部小说吗？')) {
        return;
    }
    
    showLoading('删除中...');
    
    try {
        const response = await fetch(`${API_BASE}/api/novel/${novelId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('删除成功', 'success');
            await loadNovels();
        } else {
            showToast(data.message || '删除失败', 'error');
        }
    } catch (error) {
        console.error('删除失败:', error);
        showToast('删除失败：' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// 删除任务
async function deleteTask(taskId) {
    if (!confirm('确定要删除这个任务吗?')) {
        return;
    }
    
    showLoading('删除中...');
    
    try {
        const response = await fetch(`${API_BASE}/api/task/${taskId}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('删除成功', 'success');
            await loadTasks();
        } else {
            showToast(data.message || '删除失败', 'error');
        }
    } catch (error) {
        console.error('删除失败:', error);
        showToast('删除失败：' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// 生成漫画
async function generateManga() {
    if (!selectedNovelId) {
        showToast('请先选择小说', 'error');
        return;
    }
    
    const style = mangaStyle.value;
    const count = parseInt(panelsCount.value);
    
    if (count < 1 || count > 20) {
        showToast('分镜数量必须在 1-20 之间', 'error');
        return;
    }
    
    showLoading('生成中...');
    
    try {
        const response = await fetch(`${API_BASE}/api/generate-manga`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                novel_id: selectedNovelId,
                manga_style: style,
                panels_count: count
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showToast('任务已创建，正在生成漫画...', 'success');
            
            // 刷新任务列表
            await loadTasks();
            
            // 开始轮询任务状态
            startTaskPolling(data.task_id);
        } else {
            showToast(data.message || '生成失败', 'error');
        }
    } catch (error) {
        console.error('生成失败:', error);
        showToast('生成失败：' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// 加载任务列表
async function loadTasks() {
    try {
        const response = await fetch(`${API_BASE}/api/tasks`);
        const data = await response.json();
        
        if (data.success) {
            tasks = data.tasks || [];
            renderTasksList();
            
            // 为进行中的任务启动轮询
            tasks.forEach(task => {
                if (task.status === 'processing' && !taskPollingIntervals[task.id]) {
                    startTaskPolling(task.id);
                }
            });
        }
    } catch (error) {
        console.error('加载任务列表失败:', error);
    }
}

// 渲染任务列表
function renderTasksList() {
    if (tasks.length === 0) {
        tasksList.innerHTML = '<p class="empty-message">暂无任务</p>';
        return;
    }
    
    tasksList.innerHTML = tasks.map(task => `
        <div class="task-item">
            <div class="task-header">
                <span class="task-title">${escapeHtml(task.novel_title)}</span>
                <span class="task-status status-${task.status}">${getStatusText(task.status)}</span>
            </div>
            <div class="task-info">
                风格: ${getStyleText(task.manga_style)} | 分镜: ${task.panels_count}
            </div>
            ${task.status === 'processing' ? `
                <div class="task-progress">
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${task.progress || 0}%"></div>
                    </div>
                    <p style="font-size: 0.85rem; color: #666; margin-top: 4px;">${task.progress || 0}%</p>
                </div>
            ` : ''}
            <div class="task-actions">
                ${task.status === 'completed' ? `
                    <button class="btn btn-view" onclick="viewManga('${task.task_id}')">查看</button>
                    <button class="btn btn-download" onclick="downloadManga('${task.task_id}')">下载</button>
                ` : ''}
                <button class="btn btn-danger" onclick="deleteTask('${task.task_id}')">删除</button>
            </div>
        </div>
    `).join('');
}

// 开始轮询任务状态
function startTaskPolling(taskId) {
    if (taskPollingIntervals[taskId]) {
        return;
    }
    
    taskPollingIntervals[taskId] = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE}/api/task-status/${taskId}`);
            const data = await response.json();
            
            if (data.status === 'completed' || data.status === 'failed') {
                // 停止轮询
                clearInterval(taskPollingIntervals[taskId]);
                delete taskPollingIntervals[taskId];
                
                // 刷新任务列表
                await loadTasks();
                
                if (data.status === 'completed') {
                    showToast('漫画生成完成！', 'success');
                } else {
                    showToast('漫画生成失败', 'error');
                }
            } else {
                // 更新任务状态
                const taskIndex = tasks.findIndex(t => t.id === taskId);
                if (taskIndex !== -1) {
                    tasks[taskIndex] = { ...tasks[taskIndex], ...data };
                    renderTasksList();
                }
            }
        } catch (error) {
            console.error('轮询任务状态失败:', error);
        }
    }, 3000); // 每3秒轮询一次
}

// 查看漫画
async function viewManga(taskId) {
    showLoading('加载中...');
    
    try {
        const response = await fetch(`${API_BASE}/api/task-status/${taskId}`);
        const data = await response.json();
        
        if (data.status === 'completed') {
            renderMangaPreview(data);
        } else {
            showToast('漫画尚未生成完成', 'info');
        }
    } catch (error) {
        console.error('加载漫画失败:', error);
        showToast('加载失败：' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// 渲染漫画预览
function renderMangaPreview(taskData) {
    const panels = taskData.panels || [];
    
    if (panels.length === 0) {
        mangaPreview.innerHTML = '<p class="empty-message">暂无分镜图像</p>';
        return;
    }
    
    mangaPreview.innerHTML = `
        <div class="preview-header">
            <h3 class="preview-title">${escapeHtml(taskData.novel_title)}</h3>
            <p class="preview-info">风格: ${getStyleText(taskData.manga_style)} | 分镜数: ${panels.length}</p>
        </div>
        <div class="preview-panels">
            ${panels.map((panel, index) => `
                <div class="panel-item" onclick="openImageModal('${panel}')">
                    <img src="${panel}" alt="分镜 ${index + 1}" loading="lazy">
                    <span class="panel-number">#${index + 1}</span>
                </div>
            `).join('')}
        </div>
    `;
    
    // 滚动到预览区域
    mangaPreview.scrollIntoView({ behavior: 'smooth' });
}

// 下载漫画
function downloadManga(taskId) {
    window.open(`${API_BASE}/api/download-manga/${taskId}`, '_blank');
}

// 打开图片模态框（简单实现）
function openImageModal(imageSrc) {
    window.open(imageSrc, '_blank');
}

// 工具函数
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function getStatusText(status) {
    const statusMap = {
        'pending': '等待中',
        'processing': '生成中',
        'completed': '已完成',
        'failed': '失败'
    };
    return statusMap[status] || status;
}

function getStyleText(style) {
    const styleMap = {
        'anime': '动漫风格',
        'default': '默认风格',
        'realistic': '写实风格',
        'sketch': '素描风格'
    };
    return styleMap[style] || style;
}

function showLoading(text = '处理中...') {
    loadingOverlay.querySelector('.loading-text').textContent = text;
    loadingOverlay.style.display = 'flex';
}

function hideLoading() {
    loadingOverlay.style.display = 'none';
}

function showToast(message, type = 'info') {
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// 清理轮询
window.addEventListener('beforeunload', () => {
    Object.values(taskPollingIntervals).forEach(interval => {
        clearInterval(interval);
    });
});

