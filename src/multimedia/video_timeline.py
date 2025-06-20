"""
视频时间轴管理模块
处理音频段与图像的精确同步，创建视频合成的时间轴
"""

import os
import logging
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum

# 配置日志
logger = logging.getLogger(__name__)

class TransitionType(Enum):
    """转场类型枚举"""
    CUT = "cut"          # 直接切换
    FADE = "fade"        # 淡入淡出
    DISSOLVE = "dissolve" # 溶解
    SLIDE = "slide"      # 滑动
    WIPE = "wipe"        # 擦除

@dataclass
class TimelineSegment:
    """时间轴片段"""
    start_time: float           # 开始时间(秒)
    duration: float             # 持续时间(秒)
    image_path: str             # 图像文件路径
    slide_index: int            # 幻灯片索引
    transition_type: TransitionType = TransitionType.FADE
    transition_duration: float = 0.3
    
    @property
    def end_time(self) -> float:
        """结束时间"""
        return self.start_time + self.duration
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'start_time': self.start_time,
            'duration': self.duration,
            'end_time': self.end_time,
            'image_path': self.image_path,
            'slide_index': self.slide_index,
            'transition_type': self.transition_type.value,
            'transition_duration': self.transition_duration
        }

@dataclass
class VideoTimeline:
    """视频时间轴"""
    segments: List[TimelineSegment]
    total_duration: float
    
    def __init__(self):
        self.segments = []
        self.total_duration = 0.0
    
    def add_segment(self, segment: TimelineSegment) -> None:
        """添加时间轴片段"""
        self.segments.append(segment)
        self._update_total_duration()
        logger.debug(f"添加时间轴片段: slide_{segment.slide_index}, {segment.duration:.2f}s")
    
    def _update_total_duration(self) -> None:
        """更新总时长"""
        if self.segments:
            self.total_duration = max(seg.end_time for seg in self.segments)
    
    def get_segment_at_time(self, time: float) -> Optional[TimelineSegment]:
        """获取指定时间的片段"""
        for segment in self.segments:
            if segment.start_time <= time <= segment.end_time:
                return segment
        return None
    
    def validate(self) -> List[str]:
        """验证时间轴完整性"""
        warnings = []
        
        if not self.segments:
            warnings.append("时间轴为空")
            return warnings
        
        # 检查时间连续性
        sorted_segments = sorted(self.segments, key=lambda x: x.start_time)
        
        for i in range(len(sorted_segments) - 1):
            current = sorted_segments[i]
            next_segment = sorted_segments[i + 1]
            
            gap = next_segment.start_time - current.end_time
            if gap > 0.1:  # 超过100ms的间隙
                warnings.append(f"时间轴间隙: slide_{current.slide_index} 和 slide_{next_segment.slide_index} 之间有 {gap:.2f}s 间隙")
            elif gap < -0.05:  # 重叠超过50ms
                warnings.append(f"时间轴重叠: slide_{current.slide_index} 和 slide_{next_segment.slide_index} 重叠 {-gap:.2f}s")
        
        # 检查图像文件存在性
        for segment in self.segments:
            if not os.path.exists(segment.image_path):
                warnings.append(f"图像文件不存在: {segment.image_path}")
        
        return warnings
    
    def to_ffmpeg_concat_format(self) -> str:
        """生成FFmpeg concat格式的文件列表"""
        lines = []
        
        for segment in self.segments:
            lines.append(f"file '{segment.image_path}'")
            lines.append(f"duration {segment.duration}")
        
        # 最后一张图片需要重复，避免FFmpeg截断
        if self.segments:
            last_segment = self.segments[-1]
            lines.append(f"file '{last_segment.image_path}'")
        
        return '\n'.join(lines)
    
    def export_timeline_info(self) -> Dict[str, Any]:
        """导出时间轴信息"""
        return {
            'total_duration': self.total_duration,
            'segment_count': len(self.segments),
            'segments': [seg.to_dict() for seg in self.segments],
            'validation_warnings': self.validate()
        }

class VideoTimelineManager:
    """视频时间轴管理器"""
    
    def __init__(self):
        self.timeline = VideoTimeline()
    
    def create_timeline_from_audio_segments(self, 
                                          images: List[str],
                                          audio_segments: List[Any],  # AudioSegmentInfo类型
                                          enable_transitions: bool = True,
                                          transition_duration: float = 0.3) -> VideoTimeline:
        """
        从音频段创建视频时间轴
        
        Args:
            images: 幻灯片图像文件列表
            audio_segments: 音频段信息列表 (来自TTS生成器)
            enable_transitions: 是否启用转场效果
            transition_duration: 转场时长
            
        Returns:
            VideoTimeline: 创建的视频时间轴
        """
        timeline = VideoTimeline()
        
        logger.info(f"创建视频时间轴: {len(images)}张图像, {len(audio_segments)}个音频段")
        
        if len(images) != len(audio_segments):
            logger.warning(f"图像数量({len(images)})与音频段数量({len(audio_segments)})不匹配")
        
        # 为每个音频段创建对应的视频片段
        for i, audio_segment in enumerate(audio_segments):
            # 获取对应的图像
            if i < len(images):
                image_path = images[i]
            else:
                # 如果图像不足，使用最后一张图
                image_path = images[-1] if images else ""
                logger.warning(f"音频段 {i} 无对应图像，使用最后一张图像")
            
            if not image_path or not os.path.exists(image_path):
                logger.error(f"图像文件不存在: {image_path}")
                continue
            
            # 创建时间轴片段
            segment = TimelineSegment(
                start_time=audio_segment.start_time,
                duration=audio_segment.duration,
                image_path=image_path,
                slide_index=audio_segment.slide_index,
                transition_type=TransitionType.FADE if enable_transitions else TransitionType.CUT,
                transition_duration=transition_duration if enable_transitions else 0.0
            )
            
            timeline.add_segment(segment)
        
        # 验证时间轴
        warnings = timeline.validate()
        if warnings:
            for warning in warnings:
                logger.warning(f"时间轴验证: {warning}")
        
        logger.info(f"时间轴创建完成: 总时长{timeline.total_duration:.2f}s, {len(timeline.segments)}个片段")
        
        return timeline
    
    def create_timeline_with_fixed_duration(self,
                                           images: List[str],
                                           slide_duration: float = 5.0,
                                           enable_transitions: bool = True,
                                           transition_duration: float = 0.3) -> VideoTimeline:
        """
        创建固定时长的视频时间轴 (当没有音频时使用)
        
        Args:
            images: 幻灯片图像文件列表
            slide_duration: 每张幻灯片显示时长
            enable_transitions: 是否启用转场效果
            transition_duration: 转场时长
            
        Returns:
            VideoTimeline: 创建的视频时间轴
        """
        timeline = VideoTimeline()
        
        logger.info(f"创建固定时长时间轴: {len(images)}张图像, 每张{slide_duration}s")
        
        current_time = 0.0
        
        for i, image_path in enumerate(images):
            if not os.path.exists(image_path):
                logger.warning(f"图像文件不存在: {image_path}")
                continue
            
            segment = TimelineSegment(
                start_time=current_time,
                duration=slide_duration,
                image_path=image_path,
                slide_index=i,
                transition_type=TransitionType.FADE if enable_transitions else TransitionType.CUT,
                transition_duration=transition_duration if enable_transitions else 0.0
            )
            
            timeline.add_segment(segment)
            current_time += slide_duration
        
        logger.info(f"固定时长时间轴创建完成: 总时长{timeline.total_duration:.2f}s")
        
        return timeline
    
    def adjust_timeline_for_sync(self, 
                                timeline: VideoTimeline,
                                target_duration: float,
                                adjustment_method: str = "proportional") -> VideoTimeline:
        """
        调整时间轴以匹配目标时长
        
        Args:
            timeline: 原时间轴
            target_duration: 目标时长
            adjustment_method: 调整方法 ("proportional", "trim", "extend")
            
        Returns:
            VideoTimeline: 调整后的时间轴
        """
        current_duration = timeline.total_duration
        
        if abs(current_duration - target_duration) < 0.1:
            logger.debug("时间轴已同步，无需调整")
            return timeline
        
        logger.info(f"调整时间轴同步: {current_duration:.2f}s → {target_duration:.2f}s")
        
        if adjustment_method == "proportional":
            # 按比例调整所有片段
            scale_factor = target_duration / current_duration
            
            adjusted_timeline = VideoTimeline()
            current_time = 0.0
            
            for segment in timeline.segments:
                adjusted_duration = segment.duration * scale_factor
                
                adjusted_segment = TimelineSegment(
                    start_time=current_time,
                    duration=adjusted_duration,
                    image_path=segment.image_path,
                    slide_index=segment.slide_index,
                    transition_type=segment.transition_type,
                    transition_duration=segment.transition_duration
                )
                
                adjusted_timeline.add_segment(adjusted_segment)
                current_time += adjusted_duration
            
            return adjusted_timeline
        
        elif adjustment_method == "trim":
            # 截断时间轴
            adjusted_timeline = VideoTimeline()
            current_time = 0.0
            
            for segment in timeline.segments:
                if current_time >= target_duration:
                    break
                
                remaining_time = target_duration - current_time
                duration = min(segment.duration, remaining_time)
                
                adjusted_segment = TimelineSegment(
                    start_time=current_time,
                    duration=duration,
                    image_path=segment.image_path,
                    slide_index=segment.slide_index,
                    transition_type=segment.transition_type,
                    transition_duration=segment.transition_duration
                )
                
                adjusted_timeline.add_segment(adjusted_segment)
                current_time += duration
            
            return adjusted_timeline
        
        else:
            logger.warning(f"不支持的调整方法: {adjustment_method}")
            return timeline 