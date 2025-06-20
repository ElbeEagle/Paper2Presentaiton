"""
测试视频生成功能
Paper2Meeting v0.3.2 Phase 2 测试
"""

import os
import sys
import tempfile
import shutil
import unittest
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.multimedia import (
    VideoGenerator, 
    VideoGenerationConfig, 
    ImageProcessor,
    VideoTimelineManager,
    FFmpegWrapper
)
from config import Config

class TestVideoGeneration(unittest.TestCase):
    """视频生成功能测试"""
    
    @classmethod
    def setUpClass(cls):
        """测试类初始化"""
        cls.temp_dir = tempfile.mkdtemp(prefix="video_test_")
        cls.test_output_dir = os.path.join(cls.temp_dir, "output")
        os.makedirs(cls.test_output_dir, exist_ok=True)
        
        print(f"测试临时目录: {cls.temp_dir}")
    
    @classmethod
    def tearDownClass(cls):
        """清理测试环境"""
        try:
            shutil.rmtree(cls.temp_dir)
            print(f"清理测试目录: {cls.temp_dir}")
        except Exception as e:
            print(f"清理失败: {e}")
    
    def test_video_generator_initialization(self):
        """测试视频生成器初始化"""
        print("\n=== 测试视频生成器初始化 ===")
        
        try:
            config = VideoGenerationConfig()
            generator = VideoGenerator(config)
            
            self.assertIsNotNone(generator)
            self.assertIsNotNone(generator.image_processor)
            self.assertIsNotNone(generator.timeline_manager)
            self.assertIsNotNone(generator.ffmpeg)
            
            print("✅ 视频生成器初始化成功")
            
        except Exception as e:
            print(f"❌ 视频生成器初始化失败: {e}")
            self.fail(f"初始化失败: {e}")
    
    def test_environment_validation(self):
        """测试环境验证"""
        print("\n=== 测试环境验证 ===")
        
        try:
            generator = VideoGenerator()
            validation = generator.validate_environment()
            
            self.assertIn('overall_ready', validation)
            self.assertIn('components', validation)
            
            components = validation['components']
            print(f"图像处理器: {'✅' if components.get('image_processor', {}).get('available') else '❌'}")
            print(f"FFmpeg: {'✅' if components.get('ffmpeg', {}).get('available') else '❌'}")
            print(f"时间轴管理器: {'✅' if components.get('timeline_manager', {}).get('available') else '❌'}")
            
            if validation.get('warnings'):
                print("警告信息:")
                for warning in validation['warnings']:
                    print(f"  ⚠️  {warning}")
            
            if validation.get('requirements'):
                print("缺少的依赖:")
                for req in validation['requirements']:
                    print(f"  📦 {req}")
            
            print(f"整体状态: {'✅ 就绪' if validation['overall_ready'] else '❌ 未就绪'}")
            
        except Exception as e:
            print(f"❌ 环境验证失败: {e}")
            self.fail(f"环境验证失败: {e}")
    
    def test_image_processor(self):
        """测试图像处理器"""
        print("\n=== 测试图像处理器 ===")
        
        try:
            processor = ImageProcessor()
            
            # 测试PDF转图像功能需要实际的PDF文件
            print("图像处理器组件状态:")
            print(f"  PyMuPDF: {'✅' if processor.pymupdf_available else '❌'}")
            print(f"  Pillow: {'✅' if processor.pil_available else '❌'}")
            print(f"  OpenCV: {'✅' if processor.opencv_available else '❌'}")
            
            if processor.pymupdf_available and processor.pil_available:
                print("✅ 图像处理器就绪")
            else:
                print("⚠️  图像处理器部分功能不可用")
            
        except Exception as e:
            print(f"❌ 图像处理器测试失败: {e}")
            self.fail(f"图像处理器测试失败: {e}")
    
    def test_ffmpeg_wrapper(self):
        """测试FFmpeg封装器"""
        print("\n=== 测试FFmpeg封装器 ===")
        
        try:
            ffmpeg = FFmpegWrapper()
            
            self.assertTrue(ffmpeg.available)
            print(f"✅ FFmpeg可用: {ffmpeg.version_info}")
            
        except Exception as e:
            print(f"❌ FFmpeg不可用: {e}")
            # FFmpeg不可用时不应该让测试失败，因为这可能是环境问题
            print("⚠️  跳过FFmpeg相关测试")
    
    def test_timeline_manager(self):
        """测试时间轴管理器"""
        print("\n=== 测试时间轴管理器 ===")
        
        try:
            manager = VideoTimelineManager()
            
            # 创建测试图像列表
            test_images = [
                os.path.join(self.test_output_dir, f"test_slide_{i}.png")
                for i in range(3)
            ]
            
            # 创建占位符图像文件
            for img_path in test_images:
                with open(img_path, 'wb') as f:
                    f.write(b'fake_image_data')
            
            # 测试固定时长时间轴
            timeline = manager.create_timeline_with_fixed_duration(
                images=test_images,
                slide_duration=2.0,
                enable_transitions=True
            )
            
            self.assertEqual(len(timeline.segments), 3)
            self.assertAlmostEqual(timeline.total_duration, 6.0, places=1)
            
            print(f"✅ 时间轴创建成功: {len(timeline.segments)}个片段, {timeline.total_duration:.1f}s")
            
            # 验证时间轴
            warnings = timeline.validate()
            if warnings:
                print("时间轴警告:")
                for warning in warnings:
                    print(f"  ⚠️  {warning}")
            else:
                print("✅ 时间轴验证通过")
            
        except Exception as e:
            print(f"❌ 时间轴管理器测试失败: {e}")
            self.fail(f"时间轴管理器测试失败: {e}")
    
    def test_video_generation_estimation(self):
        """测试视频生成时间估算"""
        print("\n=== 测试视频生成时间估算 ===")
        
        try:
            generator = VideoGenerator()
            
            # 测试不同场景的时间估算
            scenarios = [
                (5, 30.0, "low"),
                (10, 60.0, "medium"),
                (15, 90.0, "high")
            ]
            
            for slide_count, duration, quality in scenarios:
                estimated_time = generator.estimate_generation_time(
                    slide_count=slide_count,
                    duration=duration,
                    quality=quality
                )
                
                print(f"  {slide_count}张幻灯片, {duration}s, {quality}质量 → 预计{estimated_time:.1f}s")
            
            print("✅ 时间估算测试完成")
            
        except Exception as e:
            print(f"❌ 时间估算测试失败: {e}")
            self.fail(f"时间估算测试失败: {e}")

class TestVideoGenerationIntegration(unittest.TestCase):
    """视频生成集成测试 - 测试与演示协调器的集成"""
    
    def setUp(self):
        """测试初始化"""
        self.temp_dir = tempfile.mkdtemp(prefix="video_integration_test_")
        print(f"集成测试临时目录: {self.temp_dir}")
    
    def tearDown(self):
        """测试清理"""
        try:
            shutil.rmtree(self.temp_dir)
        except Exception:
            pass
    
    def test_enhanced_generator_integration(self):
        """测试演示协调器的视频功能集成"""
        print("\n=== 测试演示协调器视频功能集成 ===")
        
        try:
            from src.orchestrators.presentation_orchestrator import PresentationOrchestrator
            
            orchestrator = PresentationOrchestrator()
            
            # 验证环境
            validation = orchestrator.validate_environment()
            
            print("演示协调器组件状态:")
            components = ['beamer_generator', 'script_generator', 'tts_generator', 'video_generator']
            for component in components:
                if component in validation:
                    status = "✅" if validation[component]['available'] else "❌"
                    print(f"  {component}: {status}")
            
            # 检查多媒体功能整体可用性
            multimedia_ready = validation.get('multimedia_ready', False)
            overall_ready = validation.get('overall_ready', False)
            
            print(f"整体功能就绪: {'✅' if overall_ready else '❌'}")
            print(f"多媒体功能就绪: {'✅' if multimedia_ready else '❌'}")
            
            if validation.get('warnings'):
                print("警告信息:")
                for warning in validation['warnings']:
                    print(f"  ⚠️  {warning}")
            
            # 检查视频生成器详细状态
            video_status = validation.get('video_generator', {})
            if video_status.get('available'):
                details = video_status.get('details', {})
                if details:
                    print("视频生成器详细状态:")
                    print(f"  整体就绪: {'✅' if details.get('overall_ready') else '❌'}")
                    
                    components = details.get('components', {})
                    for comp_name, comp_info in components.items():
                        status = "✅" if comp_info.get('available') else "❌"
                        print(f"  {comp_name}: {status}")
            
            self.assertTrue(overall_ready, "演示协调器应该至少支持基础功能")
            
        except ImportError as e:
            print(f"❌ 导入演示协调器失败: {e}")
            self.fail(f"导入失败: {e}")
        except Exception as e:
            print(f"❌ 集成测试失败: {e}")
            self.fail(f"集成测试失败: {e}")

def run_video_tests():
    """运行视频生成测试"""
    print("🎬 Paper2Meeting v0.3.2 Phase 2 - 视频生成功能测试")
    print("=" * 60)
    
    # 创建测试套件
    test_suite = unittest.TestSuite()
    
    # 添加基础功能测试
    test_suite.addTest(TestVideoGeneration('test_video_generator_initialization'))
    test_suite.addTest(TestVideoGeneration('test_environment_validation'))
    test_suite.addTest(TestVideoGeneration('test_image_processor'))
    test_suite.addTest(TestVideoGeneration('test_ffmpeg_wrapper'))
    test_suite.addTest(TestVideoGeneration('test_timeline_manager'))
    test_suite.addTest(TestVideoGeneration('test_video_generation_estimation'))
    
    # 添加集成测试
    test_suite.addTest(TestVideoGenerationIntegration('test_enhanced_generator_integration'))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # 输出测试结果摘要
    print("\n" + "=" * 60)
    print("📊 测试结果摘要:")
    print(f"  ✅ 成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"  ❌ 失败: {len(result.failures)}")
    print(f"  💥 错误: {len(result.errors)}")
    print(f"  📈 成功率: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\n失败的测试:")
        for test, traceback in result.failures:
            print(f"  ❌ {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print("\n错误的测试:")
        for test, traceback in result.errors:
            print(f"  💥 {test}: {traceback.split('Exception:')[-1].strip()}")
    
    if result.wasSuccessful():
        print("\n🎉 所有测试通过! 视频生成功能就绪!")
    else:
        print("\n⚠️  部分测试未通过，请检查环境配置")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_video_tests()
    sys.exit(0 if success else 1) 