"""
Performance Optimization Integration Script
Shows how to integrate performance optimizations with the existing web automation agent
"""

import asyncio
import time
from performance_optimization import (
    PerformanceCache, 
    ConnectionPool, 
    CircuitBreaker, 
    PerformanceMonitor, 
    AsyncTaskQueue,
    OptimizedUniversalWebActionAgent,
    performance_demo,
    AIOHTTP_AVAILABLE
)

def demonstrate_cache_performance():
    """Demonstrate cache performance improvements"""
    print("\n" + "=" * 60)
    print("CACHE PERFORMANCE DEMONSTRATION")
    print("=" * 60)
    
    # Initialize cache
    cache = PerformanceCache(max_size=100, ttl=3600)
    
    # Simulate expensive operation
    def expensive_operation(data):
        time.sleep(0.1)  # Simulate processing time
        return f"processed_{data}"
    
    # Test without cache
    print("\n📊 Testing without cache:")
    start_time = time.time()
    for i in range(5):
        result = expensive_operation(f"data_{i}")
    no_cache_time = time.time() - start_time
    print(f"Time without cache: {no_cache_time:.3f}s")
    
    # Test with cache
    print("\n📊 Testing with cache:")
    start_time = time.time()
    for i in range(5):
        cache_key = f"data_{i}"
        cached_result = cache.get(cache_key)
        if cached_result is None:
            result = expensive_operation(f"data_{i}")
            cache.set(cache_key, result)
        else:
            result = cached_result
    with_cache_time = time.time() - start_time
    print(f"Time with cache: {with_cache_time:.3f}s")
    
    # Show cache statistics
    stats = cache.get_stats()
    print(f"\n💾 Cache Statistics:")
    print(f"  - Hit Rate: {stats['hit_rate']}")
    print(f"  - Hits: {stats['hits']}")
    print(f"  - Misses: {stats['misses']}")
    
    # Calculate improvement
    improvement = ((no_cache_time - with_cache_time) / no_cache_time) * 100
    print(f"\n🚀 Performance Improvement: {improvement:.1f}%")

def demonstrate_circuit_breaker():
    """Demonstrate circuit breaker pattern"""
    print("\n" + "=" * 60)
    print("CIRCUIT BREAKER DEMONSTRATION")
    print("=" * 60)
    
    # Initialize circuit breaker
    cb = CircuitBreaker(failure_threshold=3, timeout=5)
    
    # Simulate unreliable service
    def unreliable_service():
        import random
        if random.random() < 0.7:  # 70% failure rate
            raise Exception("Service temporarily unavailable")
        return "Service response"
    
    print("\n🔌 Testing circuit breaker with unreliable service:")
    for i in range(10):
        try:
            if cb.can_execute():
                result = unreliable_service()
                cb.on_success()
                print(f"  Attempt {i+1}: ✅ Success")
            else:
                print(f"  Attempt {i+1}: 🔴 Circuit breaker OPEN")
        except Exception as e:
            cb.on_failure()
            print(f"  Attempt {i+1}: ❌ Failed - {e}")
        
        # Show status
        status = cb.get_status()
        print(f"    Status: {status['state']}, Failures: {status['failure_count']}")
    
    print(f"\n📊 Final Circuit Breaker Status:")
    final_status = cb.get_status()
    for key, value in final_status.items():
        print(f"  {key}: {value}")

def demonstrate_performance_monitor():
    """Demonstrate performance monitoring"""
    print("\n" + "=" * 60)
    print("PERFORMANCE MONITORING DEMONSTRATION")
    print("=" * 60)
    
    # Initialize performance monitor
    monitor = PerformanceMonitor()
    
    # Simulate different operations
    operations = [
        ("database_query", 0.05),
        ("api_call", 0.1),
        ("file_processing", 0.2),
        ("email_sending", 0.15)
    ]
    
    print("\n📊 Monitoring various operations:")
    for operation_name, duration in operations:
        monitor.start_timer(operation_name)
        time.sleep(duration)  # Simulate operation
        monitor.end_timer(operation_name)
        print(f"  {operation_name}: {duration:.3f}s")
    
    # Run some operations multiple times
    for _ in range(3):
        monitor.start_timer("repeated_operation")
        time.sleep(0.1)
        monitor.end_timer("repeated_operation")
    
    # Get and display metrics
    metrics = monitor.get_metrics()
    print(f"\n📈 Performance Metrics:")
    for operation, stats in metrics.items():
        print(f"  {operation}:")
        print(f"    - Count: {stats['count']}")
        print(f"    - Avg Time: {stats['avg_time']:.3f}s")
        print(f"    - Min Time: {stats['min_time']:.3f}s")
        print(f"    - Max Time: {stats['max_time']:.3f}s")
        print(f"    - Total Time: {stats['total_time']:.3f}s")

async def demonstrate_async_task_queue():
    """Demonstrate async task queue"""
    print("\n" + "=" * 60)
    print("ASYNC TASK QUEUE DEMONSTRATION")
    print("=" * 60)
    
    # Initialize task queue
    queue = AsyncTaskQueue(max_workers=3)
    
    # Define async tasks
    async def task_1():
        await asyncio.sleep(0.5)
        return "Task 1 completed"
    
    async def task_2():
        await asyncio.sleep(0.3)
        return "Task 2 completed"
    
    async def task_3():
        await asyncio.sleep(0.7)
        return "Task 3 completed"
    
    async def task_4():
        await asyncio.sleep(0.2)
        return "Task 4 completed"
    
    async def task_5():
        await asyncio.sleep(0.4)
        return "Task 5 completed"
    
    # Execute tasks individually
    print("\n🔄 Executing tasks individually:")
    start_time = time.time()
    
    result1 = await queue.execute_task(task_1)
    result2 = await queue.execute_task(task_2)
    result3 = await queue.execute_task(task_3)
    result4 = await queue.execute_task(task_4)
    result5 = await queue.execute_task(task_5)
    
    individual_time = time.time() - start_time
    print(f"Individual execution time: {individual_time:.3f}s")
    
    # Execute tasks in batch
    print("\n🔄 Executing tasks in batch:")
    start_time = time.time()
    
    batch_tasks = [
        (task_1, (), {}),
        (task_2, (), {}),
        (task_3, (), {}),
        (task_4, (), {}),
        (task_5, (), {})
    ]
    
    batch_results = await queue.execute_batch(batch_tasks)
    batch_time = time.time() - start_time
    
    print(f"Batch execution time: {batch_time:.3f}s")
    print(f"Tasks completed: {len(batch_results)}")
    
    # Calculate improvement
    improvement = ((individual_time - batch_time) / individual_time) * 100
    print(f"\n🚀 Concurrent Execution Improvement: {improvement:.1f}%")

def demonstrate_connection_pool():
    """Demonstrate connection pooling"""
    print("\n" + "=" * 60)
    print("CONNECTION POOLING DEMONSTRATION")
    print("=" * 60)
    
    if not AIOHTTP_AVAILABLE:
        print("❌ aiohttp not available. Install with: pip install aiohttp")
        return
    
    async def test_connection_pool():
        pool = ConnectionPool(max_connections=5, timeout=10)
        
        try:
            session = await pool.get_session()
            if session:
                print("✅ Connection pool initialized successfully")
                print(f"  - Max connections: {pool.max_connections}")
                print(f"  - Timeout: {pool.timeout}s")
                print(f"  - Per-host limit: {pool.connection_limits['per_host']}")
            else:
                print("❌ Failed to initialize connection pool")
        finally:
            await pool.close()
    
    # Run the async test
    asyncio.run(test_connection_pool())

def main():
    """Run all performance demonstrations"""
    print("🚀 PERFORMANCE OPTIMIZATION FEATURES DEMONSTRATION")
    print("=" * 60)
    
    # Run demonstrations
    demonstrate_cache_performance()
    demonstrate_circuit_breaker()
    demonstrate_performance_monitor()
    asyncio.run(demonstrate_async_task_queue())
    demonstrate_connection_pool()
    
    print("\n" + "=" * 60)
    print("🎉 ALL PERFORMANCE DEMONSTRATIONS COMPLETED!")
    print("=" * 60)
    
    print("\n📋 Summary of Performance Optimizations:")
    print("  ✅ Caching: Reduces redundant operations and improves response times")
    print("  ✅ Circuit Breaker: Prevents cascading failures and improves reliability")
    print("  ✅ Performance Monitoring: Provides insights into system performance")
    print("  ✅ Async Task Queue: Enables concurrent execution for better throughput")
    print("  ✅ Connection Pooling: Reuses HTTP connections for better efficiency")
    
    print("\n💡 To integrate with your web automation agent:")
    print("  1. Import the performance_optimization module")
    print("  2. Wrap your UniversalWebActionAgent with OptimizedUniversalWebActionAgent")
    print("  3. Use the enhanced execute_task method with performance monitoring")
    print("  4. Monitor performance metrics and cache statistics")

if __name__ == "__main__":
    main()
