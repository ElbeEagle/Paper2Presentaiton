"""
图像处理器模块
负责PDF转高质量图像序列和图像预处理
"""

import os
import logging
import tempfile
import shutil
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict, Any
from pathlib import Path

# 配置日志
logger = logging.getLogger(__name__)

# 检查依赖可用性
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    logger.warning("PyMuPDF未安装，PDF转图像功能受限")
    PYMUPDF_AVAILABLE = False

try:
    from PIL import Image, ImageOps, ImageEnhance, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    logger.warning("Pillow未安装，图像处理功能受限")
    PIL_AVAILABLE = False

try:
    import cv2
    OPENCV_AVAILABLE = True
except ImportError:
    logger.warning("OpenCV未安装，高级图像处理功能受限")
    OPENCV_AVAILABLE = False

@dataclass
class ImageProcessingConfig:
    """图像处理配置"""
    target_resolution: Tuple[int, int] = (1920, 1080)  # 目标分辨率
    dpi: int = 300                                     # 输出DPI
    quality: str = "high"                              # 质量级别: high, medium, low
    background_color: str = "white"                    # 背景颜色
    padding: int = 50                                  # 图像边距
    enhance_contrast: bool = True                      # 是否增强对比度
    sharpen_text: bool = True                          # 是否锐化文本
    format: str = "PNG"                                # 输出格式

@dataclass
class ImageConversionResult:
    """图像转换结果"""
    images: List[str]           # 生成的图像文件列表
    total_pages: int            # 总页数
    successful_conversions: int # 成功转换的页数
    conversion_time: float      # 转换耗时
    warnings: List[str]         # 警告信息
    metadata: Dict[str, Any]    # 元数据

class ImageProcessor:
    """高质量图像处理器"""
    
    def __init__(self, config: ImageProcessingConfig = None):
        self.config = config or ImageProcessingConfig()
        
        # 检查依赖
        self.pymupdf_available = PYMUPDF_AVAILABLE
        self.pil_available = PIL_AVAILABLE
        self.opencv_available = OPENCV_AVAILABLE
        
        if not self.pymupdf_available:
            logger.error("PyMuPDF不可用，无法进行PDF转图像")
        
        if not self.pil_available:
            logger.error("Pillow不可用，无法进行图像处理")
        
        logger.info(f"ImageProcessor初始化: 目标分辨率{self.config.target_resolution}")
    
    def pdf_to_images(self, 
                     pdf_path: str,
                     output_dir: str,
                     config: Optional[ImageProcessingConfig] = None) -> ImageConversionResult:
        """
        将PDF转换为高质量图像序列
        
        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录
            config: 图像处理配置
            
        Returns:
            ImageConversionResult: 转换结果
        """
        import time
        start_time = time.time()
        
        if not self.pymupdf_available:
            raise RuntimeError("PyMuPDF不可用，无法转换PDF")
        
        config = config or self.config
        os.makedirs(output_dir, exist_ok=True)
        
        logger.info(f"开始PDF转图像: {pdf_path}")
        
        warnings = []
        images = []
        
        try:
            # 打开PDF文档
            doc = fitz.open(pdf_path)
            total_pages = len(doc)
            
            logger.info(f"PDF包含{total_pages}页")
            
            # 计算最佳DPI
            optimal_dpi = self._calculate_optimal_dpi(
                config.target_resolution, 
                config.quality
            )
            
            # 逐页转换
            for page_num in range(total_pages):
                try:
                    page = doc.load_page(page_num)
                    
                    # 创建转换矩阵
                    mat = fitz.Matrix(optimal_dpi/72, optimal_dpi/72)
                    
                    # 渲染页面为像素图
                    pix = page.get_pixmap(matrix=mat, alpha=False)
                    
                    # 保存图像
                    image_filename = f"slide_{page_num:03d}.png"
                    image_path = os.path.join(output_dir, image_filename)
                    pix.save(image_path)
                    
                    images.append(image_path)
                    logger.debug(f"转换页面 {page_num + 1}/{total_pages}: {image_path}")
                    
                except Exception as e:
                    logger.error(f"转换页面 {page_num + 1} 失败: {e}")
                    warnings.append(f"页面 {page_num + 1} 转换失败: {e}")
            
            doc.close()
            
            conversion_time = time.time() - start_time
            logger.info(f"PDF转图像完成: {len(images)}/{total_pages}页成功, 耗时{conversion_time:.2f}s")
            
            return ImageConversionResult(
                images=images,
                total_pages=total_pages,
                successful_conversions=len(images),
                conversion_time=conversion_time,
                warnings=warnings,
                metadata={
                    'dpi': optimal_dpi,
                    'format': 'PNG',
                    'pdf_path': pdf_path,
                    'output_dir': output_dir
                }
            )
            
        except Exception as e:
            logger.error(f"PDF转图像失败: {e}")
            raise RuntimeError(f"PDF转图像失败: {e}")
    
    def process_slide_images(self, 
                           images: List[str],
                           output_dir: str,
                           config: Optional[ImageProcessingConfig] = None) -> List[str]:
        """
        处理和优化幻灯片图像
        
        Args:
            images: 输入图像列表
            output_dir: 输出目录
            config: 处理配置
            
        Returns:
            List[str]: 处理后的图像列表
        """
        if not self.pil_available:
            logger.warning("Pillow不可用，返回原始图像")
            return images
        
        config = config or self.config
        os.makedirs(output_dir, exist_ok=True)
        
        logger.info(f"开始处理{len(images)}张幻灯片图像")
        
        processed_images = []
        
        for i, image_path in enumerate(images):
            try:
                processed_path = self._process_single_image(
                    image_path, 
                    output_dir, 
                    i, 
                    config
                )
                processed_images.append(processed_path)
                logger.debug(f"处理图像 {i + 1}/{len(images)}: {processed_path}")
                
            except Exception as e:
                logger.error(f"处理图像失败 {image_path}: {e}")
                # 使用原图作为备选
                processed_images.append(image_path)
        
        logger.info(f"图像处理完成: {len(processed_images)}张图像")
        return processed_images
    
    def _process_single_image(self, 
                             image_path: str, 
                             output_dir: str, 
                             index: int,
                             config: ImageProcessingConfig) -> str:
        """处理单张图像"""
        
        with Image.open(image_path) as img:
            # 转换为RGB模式
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 调整尺寸保持比例
            img = self._resize_maintain_aspect_ratio(img, config.target_resolution)
            
            # 添加背景和边距
            img = self._add_background_and_padding(
                img, 
                config.target_resolution,
                config.background_color,
                config.padding
            )
            
            # 图像质量增强
            if config.enhance_contrast:
                img = self._enhance_contrast(img)
            
            if config.sharpen_text:
                img = self._sharpen_text(img)
            
            # 保存处理后的图像
            output_filename = f"processed_slide_{index:03d}.{config.format.lower()}"
            output_path = os.path.join(output_dir, output_filename)
            
            save_kwargs = {'format': config.format}
            if config.format.upper() in ['JPEG', 'JPG']:
                save_kwargs['quality'] = 95
                save_kwargs['optimize'] = True
            elif config.format.upper() == 'PNG':
                save_kwargs['optimize'] = True
            
            img.save(output_path, **save_kwargs)
        
        return output_path
    
    def _calculate_optimal_dpi(self, 
                              target_resolution: Tuple[int, int], 
                              quality: str) -> float:
        """计算最佳DPI"""
        
        base_dpi = 150  # 基础DPI
        
        # 根据目标分辨率调整
        width, height = target_resolution
        resolution_factor = (width * height) / (1920 * 1080)  # 相对于Full HD的比例
        
        # 根据质量级别调整
        quality_multipliers = {
            'low': 0.8,
            'medium': 1.0,
            'high': 1.5
        }
        
        quality_factor = quality_multipliers.get(quality, 1.0)
        
        optimal_dpi = base_dpi * resolution_factor * quality_factor
        
        # 限制DPI范围
        optimal_dpi = max(100, min(optimal_dpi, 300))
        
        logger.debug(f"计算DPI: 分辨率{target_resolution}, 质量{quality} → {optimal_dpi:.0f}DPI")
        
        return optimal_dpi
    
    def _resize_maintain_aspect_ratio(self, 
                                    img: Image.Image, 
                                    target_size: Tuple[int, int]) -> Image.Image:
        """调整图像尺寸并保持长宽比"""
        
        target_width, target_height = target_size
        original_width, original_height = img.size
        
        # 计算缩放比例
        scale_x = target_width / original_width
        scale_y = target_height / original_height
        scale = min(scale_x, scale_y)  # 保持比例，使图像完全适应目标尺寸
        
        # 计算新尺寸
        new_width = int(original_width * scale)
        new_height = int(original_height * scale)
        
        # 使用高质量重采样
        img_resized = img.resize((new_width, new_height), Image.LANCZOS)
        
        return img_resized
    
    def _add_background_and_padding(self, 
                                  img: Image.Image, 
                                  target_size: Tuple[int, int],
                                  background_color: str,
                                  padding: int) -> Image.Image:
        """添加背景和边距"""
        
        target_width, target_height = target_size
        
        # 创建背景图像
        background = Image.new('RGB', target_size, color=background_color)
        
        # 计算居中位置
        img_width, img_height = img.size
        x = (target_width - img_width) // 2
        y = (target_height - img_height) // 2
        
        # 确保有足够的边距
        if x < padding:
            # 需要进一步缩小图像
            scale_factor = (target_width - 2 * padding) / img_width
            new_width = int(img_width * scale_factor)
            new_height = int(img_height * scale_factor)
            img = img.resize((new_width, new_height), Image.LANCZOS)
            
            # 重新计算居中位置
            x = (target_width - new_width) // 2
            y = (target_height - new_height) // 2
        
        # 粘贴图像到背景
        background.paste(img, (x, y))
        
        return background
    
    def _enhance_contrast(self, img: Image.Image) -> Image.Image:
        """增强对比度"""
        try:
            enhancer = ImageEnhance.Contrast(img)
            enhanced = enhancer.enhance(1.1)  # 轻微增强对比度
            return enhanced
        except Exception as e:
            logger.debug(f"对比度增强失败: {e}")
            return img
    
    def _sharpen_text(self, img: Image.Image) -> Image.Image:
        """锐化文本"""
        try:
            # 使用UnsharpMask滤镜
            sharpened = img.filter(ImageFilter.UnsharpMask(
                radius=0.5,     # 锐化半径
                percent=150,    # 锐化强度
                threshold=3     # 锐化阈值
            ))
            return sharpened
        except Exception as e:
            logger.debug(f"文本锐化失败: {e}")
            return img
    
    def get_image_info(self, image_path: str) -> Dict[str, Any]:
        """获取图像信息"""
        if not self.pil_available or not os.path.exists(image_path):
            return {}
        
        try:
            with Image.open(image_path) as img:
                return {
                    'path': image_path,
                    'size': img.size,
                    'mode': img.mode,
                    'format': img.format,
                    'file_size': os.path.getsize(image_path)
                }
        except Exception as e:
            logger.error(f"获取图像信息失败 {image_path}: {e}")
            return {}
    
    def validate_images(self, images: List[str]) -> Dict[str, Any]:
        """验证图像列表"""
        validation_result = {
            'total_images': len(images),
            'valid_images': 0,
            'invalid_images': [],
            'size_consistency': True,
            'format_consistency': True,
            'resolutions': [],
            'formats': set()
        }
        
        for image_path in images:
            if os.path.exists(image_path):
                info = self.get_image_info(image_path)
                if info:
                    validation_result['valid_images'] += 1
                    validation_result['resolutions'].append(info['size'])
                    validation_result['formats'].add(info.get('format', 'Unknown'))
                else:
                    validation_result['invalid_images'].append(image_path)
            else:
                validation_result['invalid_images'].append(image_path)
        
        # 检查尺寸一致性
        if validation_result['resolutions']:
            first_size = validation_result['resolutions'][0]
            validation_result['size_consistency'] = all(
                size == first_size for size in validation_result['resolutions']
            )
        
        # 检查格式一致性
        validation_result['format_consistency'] = len(validation_result['formats']) <= 1
        
        return validation_result 