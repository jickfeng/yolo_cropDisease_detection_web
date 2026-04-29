<template>
	<div class="knowledge-container layout-padding">
		<div class="knowledge-card">
			<el-container class="full-height">
				<!-- 左侧菜单 -->
				<el-aside width="260px" class="aside-menu">
					<div class="aside-header">
						<el-icon><Reading /></el-icon>
						<span>作物百科分类</span>
					</div>
					
					<!-- 搜索框 -->
					<div class="search-box">
						<el-input
							v-model="state.searchQuery"
							placeholder="搜索病害或作物..."
							prefix-icon="Search"
							clearable
							@keyup.enter="handleSearch"
						/>
					</div>

					<el-scrollbar>
						<div
							v-for="item in state.categoryList"
							:key="item.id"
							class="category-item"
							:class="{ active: state.activeFile === item.id && !state.isSearching }"
							@click="loadContent(item.id)"
						>
							<el-icon class="category-icon"><Memo /></el-icon>
							<span class="category-name">{{ item.name }}</span>
							<el-icon v-if="state.activeFile === item.id && !state.isSearching" class="active-arrow"><ArrowRight /></el-icon>
						</div>
					</el-scrollbar>
				</el-aside>

				<!-- 右侧内容 -->
				<el-main class="content-main">
					<div v-if="state.loading" class="loading-state">
						<el-icon class="is-loading"><Loading /></el-icon>
						<span>加载中...</span>
					</div>
					
					<div v-else-if="state.isSearching" class="search-results">
						<div class="results-header">
							<h3>搜索结果: "{{ state.searchQuery }}"</h3>
							<el-button link type="primary" @click="cancelSearch">返回分类</el-button>
						</div>
						<div v-if="state.searchResults.length === 0" class="no-results">
							未找到相关内容
						</div>
						<div v-else class="results-list">
							<div v-for="(result, index) in state.searchResults" :key="index" class="result-card">
								<div class="result-source">来源: {{ result.source }}</div>
								<div class="result-text" v-html="result.content"></div>
							</div>
						</div>
					</div>

					<div v-else-if="state.content" class="markdown-body" v-html="renderedContent"></div>
					<div v-else class="empty-state">
						<el-empty description="请选择左侧分类开始查看" :image-size="200" />
					</div>
				</el-main>
			</el-container>
		</div>
	</div>
</template>

<script setup lang="ts" name="knowledgeBase">
import { reactive, onMounted, computed } from 'vue';
import { ElMessage } from 'element-plus';
import { Reading, Memo, ArrowRight, Loading, Search } from '@element-plus/icons-vue';
import request from '/@/utils/request';
import { marked } from 'marked';
import { useRoute } from 'vue-router';

const state = reactive({
	categoryList: [] as any[],
	activeFile: '',
	content: '',
	loading: false,
	searchQuery: '',
	isSearching: false,
	searchResults: [] as any[],
});

const route = useRoute();

// 使用 marked 渲染 Markdown
const renderedContent = computed(() => {
	if (!state.content) return '';
	return marked.parse(state.content);
});

// 获取分类列表
const getCategoryList = async () => {
	try {
		const res = await request.get('/flask/api/rag/files');
		if (res.code === 0) {
			state.categoryList = res.data;
			if (state.categoryList.length > 0) {
				loadContent(state.categoryList[0].id);
			}
		}
	} catch (error) {
		ElMessage.error('获取分类列表失败');
	}
};

// 加载文件内容
const loadContent = async (filename: string) => {
	state.isSearching = false;
	state.activeFile = filename;
	state.loading = true;
	try {
		const res = await request.get('/flask/api/rag/content', {
			params: { file: filename }
		});
		if (res.code === 0) {
			state.content = res.data;
		}
	} catch (error) {
		ElMessage.error('加载内容失败');
	} finally {
		state.loading = false;
	}
};

// 搜索功能
const handleSearch = async () => {
	if (!state.searchQuery.trim()) return;
	
	state.loading = true;
	state.isSearching = true;
	try {
		const res = await request.get('/flask/api/rag/search', {
			params: { query: state.searchQuery }
		});
		if (res.code === 0) {
			state.searchResults = res.data;
		}
	} catch (error) {
		ElMessage.error('搜索失败');
	} finally {
		state.loading = false;
	}
};

const cancelSearch = () => {
	state.isSearching = false;
	if (state.activeFile) {
		loadContent(state.activeFile);
	}
};

onMounted(() => {
	getCategoryList();
	
	// 如果 URL 中有搜索参数，执行搜索
	if (route.query.search) {
		state.searchQuery = route.query.search as string;
		handleSearch();
	}
});
</script>

<style scoped lang="scss">
.knowledge-container {
	height: 100%;
	width: 100%;
	padding: 20px;
	box-sizing: border-box;
	background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);

	.knowledge-card {
		height: 100%;
		background: rgba(255, 255, 255, 0.9);
		backdrop-filter: blur(10px);
		border-radius: 12px;
		box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
		overflow: hidden;
		display: flex;
		border: 1px solid rgba(255, 255, 255, 0.3);
	}
}

.full-height {
	height: 100%;
}

.aside-menu {
	border-right: 1px solid #ebeef5;
	background-color: #fcfdfe;
	display: flex;
	flex-direction: column;

	.aside-header {
		padding: 24px 20px;
		font-size: 18px;
		font-weight: bold;
		color: #409eff;
		display: flex;
		align-items: center;
		gap: 10px;
		border-bottom: 1px solid #f0f2f5;
	}

	.search-box {
		padding: 10px 20px;
		border-bottom: 1px solid #f0f2f5;
	}

	.category-item {
		padding: 16px 20px;
		cursor: pointer;
		display: flex;
		align-items: center;
		transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
		color: #606266;
		position: relative;
		border-left: 3px solid transparent;

		&:hover {
			background-color: #f0f7ff;
			color: #409eff;
		}

		&.active {
			background-color: #ecf5ff;
			color: #409eff;
			font-weight: bold;
			border-left-color: #409eff;
		}

		.category-icon {
			margin-right: 12px;
			font-size: 16px;
		}

		.category-name {
			flex: 1;
			font-size: 15px;
		}

		.active-arrow {
			font-size: 14px;
		}
	}
}

.content-main {
	padding: 40px 60px;
	background-color: #fff;
	overflow-y: auto;

	.loading-state {
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		height: 100%;
		color: #909399;
		gap: 12px;
		
		.is-loading {
			font-size: 32px;
		}
	}

	.empty-state {
		display: flex;
		align-items: center;
		justify-content: center;
		height: 100%;
	}

	.search-results {
		text-align: left;
		
		.results-header {
			display: flex;
			justify-content: space-between;
			align-items: center;
			margin-bottom: 24px;
			padding-bottom: 12px;
			border-bottom: 2px solid #f0f2f5;
			
			h3 {
				margin: 0;
				color: #303133;
			}
		}

		.results-list {
			.result-card {
				background: #f8fafc;
				padding: 20px;
				border-radius: 8px;
				margin-bottom: 16px;
				border: 1px solid #edf2f7;
				transition: all 0.3s;
				
				&:hover {
					box-shadow: 0 4px 12px rgba(0,0,0,0.05);
					border-color: #409eff;
				}
				
				.result-source {
					font-size: 13px;
					color: #409eff;
					font-weight: bold;
					margin-bottom: 10px;
					text-transform: uppercase;
					letter-spacing: 1px;
				}
				
				.result-text {
					color: #4a5568;
					line-height: 1.6;
					font-size: 15px;
				}
			}
		}

		.no-results {
			text-align: center;
			padding: 40px;
			color: #909399;
			font-size: 16px;
		}
	}
}

/* Markdown 样式美化 */
.markdown-body {
	color: #2c3e50;
	line-height: 1.8;
	font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
	text-align: left;

	:deep(h1) {
		font-size: 32px;
		margin-bottom: 30px;
		color: #303133;
		border-bottom: 2px solid #ebedf0;
		padding-bottom: 10px;
	}

	:deep(h2) {
		font-size: 24px;
		margin-top: 40px;
		margin-bottom: 20px;
		color: #409eff;
		display: flex;
		align-items: center;
		
		&::before {
			content: '';
			display: inline-block;
			width: 6px;
			height: 24px;
			background: #409eff;
			margin-right: 12px;
			border-radius: 3px;
		}
	}

	:deep(p) {
		margin-bottom: 16px;
		font-size: 16px;
		color: #4a5568;
	}

	:deep(strong) {
		color: #e6a23c;
		background: rgba(230, 162, 60, 0.1);
		padding: 2px 4px;
		border-radius: 4px;
	}

	:deep(ul) {
		margin-bottom: 20px;
		padding-left: 20px;
		
		li {
			margin-bottom: 8px;
			list-style-type: disc;
			color: #4a5568;
		}
	}

	:deep(hr) {
		margin: 40px 0;
		border: none;
		border-top: 1px dashed #dcdfe6;
	}
}
</style>
