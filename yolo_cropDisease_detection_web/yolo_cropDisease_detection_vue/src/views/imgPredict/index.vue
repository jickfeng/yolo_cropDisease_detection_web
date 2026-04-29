<template>
	<div class="system-predict-container layout-padding">
		<div class="system-predict-padding layout-padding-auto layout-padding-view">
			<div class="header">
				<div class="weight">
					<el-select v-model="kind" placeholder="请选择作物种类" size="large" style="width: 200px" @change="getData">
						<el-option v-for="item in state.kind_items" :key="item.value" :label="item.label"
							:value="item.value" />
					</el-select>
				</div>
				<div class="weight">
					<el-select v-model="weight" placeholder="请选择模型" size="large" style="margin-left: 20px;width: 200px">
						<el-option v-for="item in state.weight_items" :key="item.value" :label="item.label"
							:value="item.value" />
					</el-select>
				</div>
				<div class="conf" style="margin-left: 20px;display: flex; flex-direction: row; align-items: center;">
					<div
						style="font-size: 14px;margin-right: 20px;color: #909399; white-space: nowrap;">
						设置最小置信度阈值</div>
					<el-slider v-model="conf" :format-tooltip="formatTooltip" style="width: 150px;" />
				</div>
				<div class="button-section" style="margin-left: auto;">
					<el-button type="primary" size="large" @click="upData" class="predict-button" :loading="isPredicting">开始预测</el-button>
				</div>
			</div>
			
			<el-card shadow="hover" class="card">
				<el-upload
					v-model="state.img"
					ref="uploadFile"
					class="avatar-uploader"
					action="http://localhost:9999/files/upload"
					:show-file-list="false"
					:on-success="handleAvatarSuccessone"
					drag
				>
					<img v-if="imageUrl" :src="imageUrl" class="avatar" />
					<div v-else class="upload-placeholder">
						<el-icon class="avatar-uploader-icon"><Plus /></el-icon>
						<div class="el-upload__text">点击或将图片拖拽到此处上传</div>
						<div class="el-upload__hint">支持 JPG/PNG/JPEG 格式</div>
					</div>
				</el-upload>
			</el-card>

			<!-- 结果与建议左右并排展示 -->
			<el-row :gutter="20" class="results-row" v-if="(state.predictionResult.tableData && state.predictionResult.tableData.length > 0) || isLoadingAdvice">
				<!-- 预测结果展示 -->
				<el-col :span="12">
					<el-card class="result-section">
						<template #header>
							<div class="result-header">
								<span>🎯 识别结果分析</span>
								<el-tag type="info" size="small" style="margin-left: 10px;" v-if="state.predictionResult.allTime">总耗时: {{ state.predictionResult.allTime }}</el-tag>
							</div>
						</template>
						<el-table :data="state.predictionResult.tableData" style="width: 100%" stripe border height="200px">
							<el-table-column prop="label" label="识别到的目标 / 病害" align="center">
								<template #default="scope">
									<strong>{{ scope.row.label }}</strong>
								</template>
							</el-table-column>
							<el-table-column prop="confidence" label="预测置信度" align="center" width="120">
								<template #default="scope">
									<el-tag :type="parseFloat(scope.row.confidence) > 80 ? 'success' : 'warning'" effect="dark">
										{{ scope.row.confidence }}
									</el-tag>
								</template>
							</el-table-column>
							<el-table-column label="操作" align="center" width="120">
								<template #default="scope">
									<el-button link type="primary" @click="goKnowledge(scope.row.label)">查看百科</el-button>
								</template>
							</el-table-column>
						</el-table>
					</el-card>
				</el-col>

				<!-- AI 病害防治建议区域 -->
				<el-col :span="12">
					<el-card class="ai-advice-section">
						<template #header>
							<div class="advice-header">
								<span>🤖 AI 病害防治建议</span>
							</div>
						</template>
						<div v-if="isLoadingAdvice" class="loading-advice">
							<el-icon class="is-loading"><Loading /></el-icon>
							<span>正在分析病害，生成防治建议...</span>
						</div>
						<div v-else-if="aiAdvice" class="advice-content" v-html="formatAdvice(aiAdvice)"></div>
						<div v-else class="no-advice">暂无建议</div>
					</el-card>
				</el-col>
			</el-row>
		</div>
	</div>
</template>

<script setup lang="ts" name="personal">
import { reactive, ref, onMounted } from 'vue';
import type { UploadInstance, UploadProps } from 'element-plus';
import { ElMessage } from 'element-plus';
import request from '/@/utils/request';
import { Plus, Loading } from '@element-plus/icons-vue';
import { useUserInfo } from '/@/stores/userInfo';
import { storeToRefs } from 'pinia';
import { formatDate } from '/@/utils/formatTime';
import { chatAPI } from '/@/api/chat';
import { useRouter } from 'vue-router';
import { marked } from 'marked';

const imageUrl = ref('');
const conf = ref(25);
const weight = ref('');
const kind = ref('');
const aiAdvice = ref('');
const isLoadingAdvice = ref(false);
const isPredicting = ref(false);
const uploadFile = ref<UploadInstance>();
const router = useRouter();
const stores = useUserInfo();
const { userInfos } = storeToRefs(stores);

const state = reactive({
	weight_items: [] as any,
	kind_items: [
		{ value: 'plantdoc_29', label: '29类全植物综合检测' },
		{ value: 'crop_12', label: '12类综合检测' },
	],
	img: '',
	predictionResult: {
		label: null as any,
		confidence: null as any,
		allTime: '',
		tableData: [] as any[]
	},
	form: {
		username: '',
		inputImg: null as any,
		weight: '',
		conf: null as any,
		kind: '',
		startTime: ''
	},
});

const formatTooltip = (val: number) => {
	return val / 100
}

const handleAvatarSuccessone: UploadProps['onSuccess'] = (response, uploadFile) => {
	imageUrl.value = URL.createObjectURL(uploadFile.raw!);
	state.img = response.data;
	
	// 上传新图片时重置之前的分析结果
	state.predictionResult.tableData = [];
	state.predictionResult.label = null;
	aiAdvice.value = '';
};

const getData = () => {
	request.get('/api/flask/file_names').then((res) => {
		if (res.code == 0) {
			res.data = JSON.parse(res.data);
			state.weight_items = res.data.weight_items.filter((item: any) => {
				// 匹配 29 类模型
				if (kind.value === 'plantdoc_29') return item.value.includes('plantdoc_unified_29');
				// 匹配 12 类模型
				if (kind.value === 'crop_12') return item.value.includes('crop_12');
				// 默认显示所有高级模型
				return item.value.includes('unified');
			});
			if (state.weight_items.length > 0) {
				weight.value = state.weight_items[0].value;
			} else {
				weight.value = '';
			}
		} else {
			ElMessage.error(res.msg);
		}
	});
};

const upData = () => {
	if (!state.img) {
		ElMessage.warning("请先上传待查验的病害图片");
		return;
	}
	if (!kind.value) {
		ElMessage.warning("请先选择作物种类");
		return;
	}
	if (!weight.value) {
		ElMessage.warning("请先选择模型");
		return;
	}

	state.form.weight = weight.value;
	state.form.conf = (parseFloat(conf.value.toString()) / 100);
	state.form.username = userInfos.value.userName;
	state.form.inputImg = state.img;
	state.form.kind = kind.value;
	state.form.startTime = formatDate(new Date(), 'YYYY-mm-dd HH:MM:SS');
	
	isPredicting.value = true;
	
	request.post('/api/flask/predict', state.form).then((res) => {
		isPredicting.value = false;
		if (res.code == 0) {
			try {
				res.data = JSON.parse(res.data);

				let labelsArr = res.data.label;
				let confsArr = res.data.confidence;
				
				if (typeof labelsArr === 'string') labelsArr = JSON.parse(labelsArr);
				if (typeof confsArr === 'string') confsArr = JSON.parse(confsArr);

				state.predictionResult.tableData = [];
				if (Array.isArray(labelsArr)) {
					labelsArr.forEach((labelStr, index) => {
						const parsedLabel = labelStr.replace(/\\u([\dA-Fa-f]{4})/g, (_, code) =>
							String.fromCharCode(parseInt(code, 16))
						);
						state.predictionResult.tableData.push({
							label: parsedLabel,
							confidence: Array.isArray(confsArr) && confsArr.length > index ? confsArr[index] : '-'
						});
					});
					state.predictionResult.label = state.predictionResult.tableData.map(item => item.label);
				} else {
					console.error("res.data.label 不是数组:", labelsArr);
				}
				
				state.predictionResult.confidence = confsArr;
				state.predictionResult.allTime = res.data.allTime;

				if (res.data.outImg) {
					imageUrl.value = res.data.outImg;
				}
				
				ElMessage.success('预测成功！');
				if (state.predictionResult.label && state.predictionResult.label.length > 0) {
					// 过滤重复的标签，减少发给 AI 的冗余词汇
					const uniqueLabels = [...new Set(state.predictionResult.label)];
					getAIAdvice(uniqueLabels, kind.value);
				}
			} catch (error) {
				console.error('解析 JSON 时出错:', error);
			}
		} else {
			ElMessage.error(res.msg || '预测失败');
		}
	}).catch(() => {
		isPredicting.value = false;
	});
};

// 获取 AI 病害防治建议
const getAIAdvice = async (labels: string[], cropKind: string) => {
	isLoadingAdvice.value = true;
	aiAdvice.value = '';
	try {
		const cropNames: Record<string, string> = { corn: '玉米', mixed: '多种作物', strawberry: '草莓', tomato: '番茄', plantdoc: '植物百科', ganju: '柑橘' };
		const cropName = cropNames[cropKind] || cropKind;
		const labelText = Array.isArray(labels) ? labels.join('、') : String(labels);
		
		// 判断是否为健康状态（不包含明显的病害关键词，或包含 healthy/leaf 等通用词）
		const diseaseKeywords = ['病', 'blight', 'spot', 'mold', 'rust', 'virus', 'mites', 'septoria', 'rot'];
		const isHealthy = !diseaseKeywords.some(keyword => labelText.toLowerCase().includes(keyword.toLowerCase()));
		
		let prompt = `我检测到${cropName}存在以下病害：${labelText}。请简要介绍这些病害的特征，并给出防治建议。`;
		if (isHealthy) {
			prompt = `我检测到${cropName}目前生长状态良好（${labelText}）。请提供详细的日常养护建议和长期病害预防方案。`;
		}

		const response = await chatAPI.sendMessage({
			message: prompt,
			history: []
		});
		aiAdvice.value = (response as any).reply || '暂无建议';
	} catch (error) {
		console.error('获取 AI 建议失败:', error);
		aiAdvice.value = '获取 AI 建议失败，请稍后重试。';
	} finally {
		isLoadingAdvice.value = false;
	}
};

// 格式化 AI 建议并美化排版
const formatAdvice = (content: string) => {
	if (!content) return '';
	// 使用专业的 marked 库渲染 Markdown
	return marked.parse(content);
};

// 跳转到百科页面并搜索
const goKnowledge = (labelText: string) => {
	router.push({
		path: '/knowledge',
		query: { search: labelText }
	});
};

onMounted(() => {
	getData();
});
</script>

<style scoped lang="scss">
.system-predict-container {
	width: 100%;
	height: 100%;
	display: flex;
	flex-direction: column;
	overflow-y: auto;
	background: radial-gradient(circle, #d3e3f1 0%, #ffffff 100%);

	.system-predict-padding {
		padding: 20px;
		flex: 1;
		width: 100%;
		// 移除 max-width，让布局填满
		margin: 0; 
	}
}

.header {
	width: 100%;
	display: flex;
	justify-content: flex-start;
	align-items: center;
	font-size: 16px;
	background: rgba(255, 255, 255, 0.8);
	backdrop-filter: blur(10px);
	padding: 15px 20px;
	border-radius: 12px;
	box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
	margin-bottom: 20px;
	flex-wrap: wrap;
	gap: 15px;
	border: 1px solid rgba(255, 255, 255, 0.3);
}

.card {
	width: 100%;
	border-radius: 12px;
	display: flex;
	justify-content: center;
	align-items: center;
	overflow: hidden;
	background: rgba(255, 255, 255, 0.7);
	backdrop-filter: blur(10px);
	box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05) !important;
	border: 1px solid rgba(255, 255, 255, 0.3) !important;
}

.avatar-uploader {
	width: 100%;
	:deep(.el-upload) {
		width: 100%;
		.el-upload-dragger {
			width: 100%;
			height: 350px;
			display: flex;
			flex-direction: column;
			justify-content: center;
			align-items: center;
			background-color: transparent;
			border: none;
			transition: all 0.3s;
			
			&:hover {
				background-color: rgba(64, 158, 255, 0.05);
			}
		}
	}

	.avatar {
		width: 100%;
		max-height: 50vh;
		object-fit: contain;
		display: block;
		border-radius: 8px;
	}
}

.upload-placeholder {
	display: flex;
	flex-direction: column;
	justify-content: center;
	align-items: center;
	width: 100%;
	
	.avatar-uploader-icon {
		font-size: 56px;
		color: #409EFF;
		margin-bottom: 20px;
	}

	.el-upload__text {
		color: #303133;
		font-size: 16px;
		font-weight: 500;
		margin-bottom: 10px;
	}

	.el-upload__hint {
		color: #909399;
		font-size: 13px;
	}
}

.results-row {
	margin-top: 20px;
	margin-bottom: 30px;
	display: flex;
	align-items: flex-start;
	width: 100%;
}

.result-section {
	width: 100%;
	border-radius: 8px;
	box-shadow: 0 2px 12px 0 rgba(0,0,0,0.05) !important;
	border: none !important;

	.result-header {
		font-size: 16px;
		font-weight: bold;
		color: #303133;
		display: flex;
		align-items: center;
	}
}

.ai-advice-section {
	width: 100%;
	border-radius: 8px;
	box-shadow: 0 2px 12px 0 rgba(0,0,0,0.05) !important;
	border: none !important;
	
	.advice-header {
		font-size: 18px;
		font-weight: bold;
		color: #409EFF;
		display: flex;
		align-items: center;
	}
	
	.loading-advice {
		display: flex;
		align-items: center;
		justify-content: center;
		gap: 10px;
		height: 200px;
		color: #909399;
		font-size: 16px;
		
		.is-loading {
			animation: rotate 1.5s linear infinite;
			font-size: 24px;
		}
	}
	
	.advice-content {
		font-size: 15px;
		line-height: 1.8;
		color: #303133;
		text-align: left;
		padding: 20px;
		background: #f7f9fb;
		border-radius: 8px;
		border-left: 4px solid #409EFF;
		height: 200px;
		overflow-y: auto;
		box-sizing: border-box;
		
		:deep(p) {
			margin-bottom: 12px;
		}
		:deep(strong) {
			color: #303133;
			font-weight: 600;
		}

		/* 自定义滚动条使内部滚动更优雅 */
		&::-webkit-scrollbar {
			width: 6px;
		}
		&::-webkit-scrollbar-thumb {
			background: #c0c4cc;
			border-radius: 3px;
		}
		&::-webkit-scrollbar-track {
			background: #f5f7fa;
		}
	}
	
	.no-advice {
		color: #909399;
		display: flex;
		justify-content: center;
		align-items: center;
		height: 200px;
		font-size: 14px;
	}
}

@keyframes rotate {
	from {
		transform: rotate(0deg);
	}
	to {
		transform: rotate(360deg);
	}
}
</style>
