"""
Example Usage: Performance Optimization with Web Automation Agent
This script demonstrates how to integrate performance optimizations with the existing agent.
"""

import asyncio
import time
from performance_optimization import OptimizedUniversalWebActionAgent

# Note: This is a demonstration script. In a real scenario, you would import
# the actual UniversalWebActionAgent from your notebook or module.

async def example_usage():
    """Example of using performance optimizations with the web automation agent"""
    
    print("🚀 Performance Optimization Example Usage")
    print("=" * 60)
    
    # In a real scenario, you would do:
    # from case_2 import UniversalWebActionAgent
    # base_agent = UniversalWebActionAgent(use_mock_llm=True, headless=True)
    # await base_agent.initialize()
    
    # For demonstration purposes, we'll create a mock base agent
    class MockBaseAgent:
        def __init__(self):
            self.llm_engine = MockLLMEngine()
        
        async def initialize(self):
            print("✅ Base agent initialized")
        
        async def _execute_on_provider(self, provider, intent):
            # Simulate provider execution
            await asyncio.sleep(0.1)
            return {
                "status": "success",
                "provider": provider,
                "action": intent.action
            }
        
        async def cleanup(self):
            print("✅ Base agent cleaned up")
    
    class MockLLMEngine:
        def parse_instruction(self, instruction):
            # Simulate instruction parsing
            return MockTaskIntent(instruction)
    
    class MockTaskIntent:
        def __init__(self, instruction):
            self.action = "send_email" if "email" in instruction.lower() else "unknown"
            self.parameters = {"recipient": "test@example.com"}
        
        def to_dict(self):
            return {"action": self.action, "parameters": self.parameters}
    
    # Initialize base agent
    base_agent = MockBaseAgent()
    await base_agent.initialize()
    
    # Wrap with performance optimizations
    optimized_agent = OptimizedUniversalWebActionAgent(
        base_agent=base_agent,
        enable_caching=True,
        max_workers=3
    )
    
    try:
        # Example 1: Single task execution with performance monitoring
        print("\n📧 Example 1: Single Task Execution")
        print("-" * 40)
        
        instruction = "Send email to alice@example.com about the project update"
        
        start_time = time.time()
        result = await optimized_agent.execute_task(instruction)
        execution_time = time.time() - start_time
        
        print(f"Instruction: {instruction}")
        print(f"Execution time: {execution_time:.3f}s")
        print(f"Status: {result.get('summary', {}).get('success_rate', 'Unknown')}")
        
        # Show performance metrics
        if 'performance_metrics' in result:
            print("\n📊 Performance Metrics:")
            for operation, metrics in result['performance_metrics'].items():
                print(f"  {operation}: {metrics['avg_time']:.3f}s avg")
        
        # Example 2: Batch task execution
        print("\n📧 Example 2: Batch Task Execution")
        print("-" * 40)
        
        batch_instructions = [
            "Send email to bob@example.com about meeting tomorrow",
            "Upload quarterly_report.pdf to cloud storage",
            "Schedule team standup meeting at 10:00 AM"
        ]
        
        start_time = time.time()
        batch_results = await optimized_agent.execute_batch_tasks(batch_instructions)
        batch_time = time.time() - start_time
        
        print(f"Batch execution time: {batch_time:.3f}s")
        print(f"Tasks completed: {len(batch_results)}")
        
        for i, result in enumerate(batch_results, 1):
            status = result.get('summary', {}).get('success_rate', 'Unknown')
            print(f"  Task {i}: {status}")
        
        # Example 3: Performance report
        print("\n📊 Example 3: Performance Report")
        print("-" * 40)
        
        report = optimized_agent.get_performance_report()
        
        print("📈 Overall Performance:")
        if report['metrics']:
            total_ops = sum(metrics['count'] for metrics in report['metrics'].values())
            avg_time = sum(metrics['total_time'] for metrics in report['metrics'].values()) / total_ops
            print(f"  Total operations: {total_ops}")
            print(f"  Average time per operation: {avg_time:.3f}s")
        
        if report['cache_stats']:
            print(f"\n💾 Cache Performance:")
            print(f"  Hit rate: {report['cache_stats']['hit_rate']}")
            print(f"  Cache size: {report['cache_stats']['size']}/{report['cache_stats']['max_size']}")
        
        print(f"\n🔌 Circuit Breaker Status:")
        for provider, status in report['circuit_breakers'].items():
            print(f"  {provider}: {status['state']} (failures: {status['failure_count']})")
        
        # Example 4: Demonstrate caching benefits
        print("\n🔄 Example 4: Caching Benefits")
        print("-" * 40)
        
        # Execute the same instruction multiple times
        repeated_instruction = "Send email to test@example.com about caching"
        
        print("Executing same instruction multiple times:")
        for i in range(3):
            start_time = time.time()
            result = await optimized_agent.execute_task(repeated_instruction)
            execution_time = time.time() - start_time
            print(f"  Attempt {i+1}: {execution_time:.3f}s")
        
        # Show final cache stats
        final_report = optimized_agent.get_performance_report()
        if final_report['cache_stats']:
            print(f"\nFinal cache hit rate: {final_report['cache_stats']['hit_rate']}")
        
    except Exception as e:
        print(f"❌ Example execution failed: {e}")
    
    finally:
        # Cleanup
        await optimized_agent.cleanup()
        await base_agent.cleanup()
    
    print("\n" + "=" * 60)
    print("✅ Example completed successfully!")
    print("=" * 60)

def show_integration_steps():
    """Show how to integrate performance optimizations"""
    print("\n🔧 Integration Steps:")
    print("=" * 60)
    
    print("""
1. Install Dependencies:
   pip install aiohttp playwright selenium fastapi uvicorn
   playwright install

2. Import Required Modules:
   from performance_optimization import OptimizedUniversalWebActionAgent
   from case_2 import UniversalWebActionAgent  # Your existing agent

3. Initialize Base Agent:
   base_agent = UniversalWebActionAgent(use_mock_llm=True, headless=True)
   await base_agent.initialize()

4. Wrap with Performance Optimizations:
   optimized_agent = OptimizedUniversalWebActionAgent(
       base_agent=base_agent,
       enable_caching=True,
       max_workers=5
   )

5. Use Enhanced Methods:
   # Single task with performance monitoring
   result = await optimized_agent.execute_task(instruction)
   
   # Batch processing
   batch_results = await optimized_agent.execute_batch_tasks(instructions)
   
   # Performance reporting
   report = optimized_agent.get_performance_report()

6. Monitor Performance:
   - Check cache hit rates
   - Monitor circuit breaker states
   - Review execution metrics
   - Optimize configuration parameters
""")

if __name__ == "__main__":
    # Show integration steps
    show_integration_steps()
    
    # Run example
    asyncio.run(example_usage())
