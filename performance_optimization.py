"""
Performance Optimization Module for Web Automation Agent
Provides caching, connection pooling, circuit breakers, and performance monitoring
"""

import asyncio
import hashlib
import json
import logging
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Any, Dict, List, Optional, Tuple

# Try to import aiohttp for connection pooling
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    print("Warning: aiohttp not installed. Install with: pip install aiohttp")

logger = logging.getLogger(__name__)


class PerformanceCache:
    """High-performance caching system with TTL and size limits"""
    
    def __init__(self, max_size: int = 1000, ttl: int = 3600):
        self.max_size = max_size
        self.ttl = ttl
        self.cache = {}
        self.access_times = {}
        self.hits = 0
        self.misses = 0
        logger.info(f"Initialized cache with max_size={max_size}, ttl={ttl}s")
    
    def _generate_key(self, *args, **kwargs) -> str:
        """Generate cache key from arguments"""
        key_data = str(args) + str(sorted(kwargs.items()))
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache with TTL check"""
        if key in self.cache:
            if time.time() - self.access_times[key] < self.ttl:
                self.hits += 1
                self.access_times[key] = time.time()
                return self.cache[key]
            else:
                # Expired, remove it
                del self.cache[key]
                del self.access_times[key]
        
        self.misses += 1
        return None
    
    def set(self, key: str, value: Any) -> None:
        """Set item in cache with eviction if needed"""
        if len(self.cache) >= self.max_size:
            # Remove least recently used item
            oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
            del self.cache[oldest_key]
            del self.access_times[oldest_key]
        
        self.cache[key] = value
        self.access_times[key] = time.time()
    
    def clear(self) -> None:
        """Clear all cached items"""
        self.cache.clear()
        self.access_times.clear()
        logger.info("Cache cleared")
    
    def get_stats(self) -> Dict:
        """Get cache performance statistics"""
        total_requests = self.hits + self.misses
        hit_rate = (self.hits / total_requests * 100) if total_requests > 0 else 0
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.2f}%",
            "size": len(self.cache),
            "max_size": self.max_size
        }


class ConnectionPool:
    """HTTP connection pooling for improved performance"""
    
    def __init__(self, max_connections: int = 10, timeout: int = 30):
        self.max_connections = max_connections
        self.timeout = timeout
        self.session = None
        self.connection_limits = {
            "total": max_connections,
            "per_host": max_connections // 2
        }
        logger.info(f"Initialized connection pool with {max_connections} max connections")
    
    async def get_session(self) -> Optional['aiohttp.ClientSession']:
        """Get or create HTTP session with connection pooling"""
        if not AIOHTTP_AVAILABLE:
            logger.warning("aiohttp not available, connection pooling disabled")
            return None
            
        if self.session is None or self.session.closed:
            connector = aiohttp.TCPConnector(
                limit=self.connection_limits["total"],
                limit_per_host=self.connection_limits["per_host"],
                enable_cleanup_closed=True,
                use_dns_cache=True,
                ttl_dns_cache=300
            )
            
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers={
                    "User-Agent": "Web-Automation-Agent/1.0",
                    "Accept-Encoding": "gzip, deflate"
                }
            )
        
        return self.session
    
    async def close(self):
        """Close the HTTP session"""
        if self.session and not self.session.closed:
            await self.session.close()
            logger.info("HTTP session closed")


class CircuitBreaker:
    """Circuit breaker pattern for fault tolerance"""
    
    def __init__(self, failure_threshold: int = 5, timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        logger.info(f"Initialized circuit breaker with threshold={failure_threshold}")
    
    def can_execute(self) -> bool:
        """Check if operation can be executed"""
        if self.state == "CLOSED":
            return True
        elif self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
                return True
            return False
        else:  # HALF_OPEN
            return True
    
    def on_success(self):
        """Record successful execution"""
        if self.state == "HALF_OPEN":
            self.state = "CLOSED"
        self.failure_count = 0
        self.last_failure_time = None
    
    def on_failure(self):
        """Record failed execution"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"
            logger.warning(f"Circuit breaker opened after {self.failure_count} failures")
    
    def get_status(self) -> Dict:
        """Get circuit breaker status"""
        return {
            "state": self.state,
            "failure_count": self.failure_count,
            "last_failure": self.last_failure_time,
            "threshold": self.failure_threshold
        }


class PerformanceMonitor:
    """Monitor and track performance metrics"""
    
    def __init__(self):
        self.metrics = defaultdict(list)
        self.start_times = {}
        logger.info("Initialized performance monitor")
    
    def start_timer(self, operation: str):
        """Start timing an operation"""
        self.start_times[operation] = time.time()
    
    def end_timer(self, operation: str):
        """End timing an operation and record metric"""
        if operation in self.start_times:
            duration = time.time() - self.start_times[operation]
            self.metrics[operation].append(duration)
            del self.start_times[operation]
    
    def get_metrics(self) -> Dict:
        """Get performance metrics summary"""
        summary = {}
        for operation, times in self.metrics.items():
            if times:
                summary[operation] = {
                    "count": len(times),
                    "avg_time": sum(times) / len(times),
                    "min_time": min(times),
                    "max_time": max(times),
                    "total_time": sum(times)
                }
        return summary
    
    def reset_metrics(self):
        """Reset all metrics"""
        self.metrics.clear()
        self.start_times.clear()
        logger.info("Performance metrics reset")


class AsyncTaskQueue:
    """Asynchronous task queue for concurrent execution"""
    
    def __init__(self, max_workers: int = 5):
        self.max_workers = max_workers
        self.semaphore = asyncio.Semaphore(max_workers)
        self.tasks = []
        logger.info(f"Initialized async task queue with {max_workers} workers")
    
    async def execute_task(self, task_func, *args, **kwargs):
        """Execute a task with concurrency control"""
        async with self.semaphore:
            return await task_func(*args, **kwargs)
    
    async def execute_batch(self, tasks: List[Tuple], max_concurrent: int = None):
        """Execute multiple tasks concurrently"""
        if max_concurrent:
            semaphore = asyncio.Semaphore(max_concurrent)
        else:
            semaphore = self.semaphore
        
        async def execute_with_semaphore(task_func, *args, **kwargs):
            async with semaphore:
                return await task_func(*args, **kwargs)
        
        # Create tasks
        task_coros = [
            execute_with_semaphore(task_func, *args, **kwargs)
            for task_func, args, kwargs in tasks
        ]
        
        # Execute concurrently
        results = await asyncio.gather(*task_coros, return_exceptions=True)
        return results


class OptimizedUniversalWebActionAgent:
    """
    Enhanced version of UniversalWebActionAgent with performance optimizations
    This class extends the original agent with caching, connection pooling, 
    circuit breakers, and performance monitoring.
    """
    
    def __init__(self, base_agent, enable_caching: bool = True, max_workers: int = 5):
        self.base_agent = base_agent
        
        # Performance optimization components
        self.enable_caching = enable_caching
        self.cache = PerformanceCache() if enable_caching else None
        self.connection_pool = ConnectionPool() if AIOHTTP_AVAILABLE else None
        self.circuit_breakers = {}
        self.performance_monitor = PerformanceMonitor()
        self.task_queue = AsyncTaskQueue(max_workers)
        
        logger.info("Initialized Optimized Universal Web Action Agent")
    
    def _get_circuit_breaker(self, provider: str) -> CircuitBreaker:
        """Get or create circuit breaker for a provider"""
        if provider not in self.circuit_breakers:
            self.circuit_breakers[provider] = CircuitBreaker()
        return self.circuit_breakers[provider]
    
    @lru_cache(maxsize=128)
    def _cached_parse_instruction(self, instruction: str):
        """Cached version of instruction parsing"""
        return self.base_agent.llm_engine.parse_instruction(instruction)
    
    async def execute_task(self, instruction: str, providers: List[str] = None) -> Dict:
        """Enhanced execute_task with performance optimizations"""
        self.performance_monitor.start_timer("total_execution")
        
        try:
            # Use cached instruction parsing if enabled
            if self.enable_caching:
                intent = self._cached_parse_instruction(instruction)
            else:
                intent = self.base_agent.llm_engine.parse_instruction(instruction)
            
            self.performance_monitor.end_timer("instruction_parsing")
            
            # Execute with circuit breaker protection
            results = {}
            for provider in providers or ["gmail", "outlook"]:
                circuit_breaker = self._get_circuit_breaker(provider)
                
                if not circuit_breaker.can_execute():
                    results[provider] = {
                        "status": "failed",
                        "error": f"Circuit breaker open for {provider}"
                    }
                    continue
                
                try:
                    self.performance_monitor.start_timer(f"provider_{provider}")
                    result = await self.base_agent._execute_on_provider(provider, intent)
                    self.performance_monitor.end_timer(f"provider_{provider}")
                    
                    if result["status"] == "success":
                        circuit_breaker.on_success()
                    else:
                        circuit_breaker.on_failure()
                    
                    results[provider] = result
                    
                except Exception as e:
                    circuit_breaker.on_failure()
                    results[provider] = {
                        "status": "failed",
                        "error": str(e),
                        "provider": provider
                    }
            
            # Generate summary with performance metrics
            summary = self._generate_optimized_summary(results, intent)
            
            self.performance_monitor.end_timer("total_execution")
            
            return {
                "instruction": instruction,
                "intent": intent.to_dict(),
                "results": results,
                "summary": summary,
                "performance_metrics": self.performance_monitor.get_metrics(),
                "cache_stats": self.cache.get_stats() if self.cache else None,
                "circuit_breaker_status": {
                    provider: cb.get_status() 
                    for provider, cb in self.circuit_breakers.items()
                }
            }
            
        except Exception as e:
            self.performance_monitor.end_timer("total_execution")
            logger.error(f"Task execution failed: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "performance_metrics": self.performance_monitor.get_metrics()
            }
    
    def _generate_optimized_summary(self, results: Dict, intent) -> Dict:
        """Generate summary with performance insights"""
        successful = sum(1 for r in results.values() if r["status"] == "success")
        failed = len(results) - successful
        
        summary = {
            "total_providers": len(results),
            "successful": successful,
            "failed": failed,
            "success_rate": f"{(successful/len(results)*100):.1f}%" if results else "0%",
            "action": intent.action,
            "timestamp": datetime.now().isoformat()
        }
        
        # Add performance insights
        metrics = self.performance_monitor.get_metrics()
        if metrics:
            summary["performance"] = {
                "total_execution_time": metrics.get("total_execution", {}).get("avg_time", 0),
                "instruction_parsing_time": metrics.get("instruction_parsing", {}).get("avg_time", 0),
                "provider_execution_times": {
                    k.replace("provider_", ""): v.get("avg_time", 0)
                    for k, v in metrics.items() if k.startswith("provider_")
                }
            }
        
        return summary
    
    async def execute_batch_tasks(self, tasks: List[str], providers: List[str] = None) -> List[Dict]:
        """Execute multiple tasks concurrently with performance optimization"""
        logger.info(f"Executing batch of {len(tasks)} tasks")
        
        # Prepare tasks for concurrent execution
        task_functions = [
            (self.execute_task, (task,), {"providers": providers})
            for task in tasks
        ]
        
        # Execute concurrently
        results = await self.task_queue.execute_batch(task_functions)
        
        return results
    
    async def cleanup(self):
        """Enhanced cleanup with performance components"""
        if self.connection_pool:
            await self.connection_pool.close()
        
        if self.cache:
            self.cache.clear()
        
        logger.info("Optimized agent cleanup complete")
    
    def get_performance_report(self) -> Dict:
        """Generate comprehensive performance report"""
        return {
            "metrics": self.performance_monitor.get_metrics(),
            "cache_stats": self.cache.get_stats() if self.cache else None,
            "circuit_breakers": {
                provider: cb.get_status() 
                for provider, cb in self.circuit_breakers.items()
            },
            "task_queue": {
                "max_workers": self.task_queue.max_workers,
                "active_tasks": len(self.task_queue.tasks)
            }
        }


async def performance_demo():
    """Demonstrate performance optimization features"""
    print("\n" + "=" * 60)
    print("PERFORMANCE OPTIMIZATION DEMO")
    print("=" * 60)
    
    # Import the base agent classes
    try:
        from case_2 import UniversalWebActionAgent
    except ImportError:
        print("❌ Could not import base agent classes. Make sure the notebook is loaded.")
        return
    
    # Initialize base agent
    base_agent = UniversalWebActionAgent(use_mock_llm=True, headless=True)
    
    # Initialize optimized agent
    agent = OptimizedUniversalWebActionAgent(
        base_agent=base_agent,
        enable_caching=True,
        max_workers=3
    )
    
    try:
        await base_agent.initialize()
        
        # Test 1: Caching demonstration
        print("\n🧪 Test 1: Instruction Caching")
        print("-" * 40)
        
        instruction = "Send email to test@example.com about project update"
        
        # First execution (cache miss)
        start_time = time.time()
        result1 = await agent.execute_task(instruction)
        time1 = time.time() - start_time
        
        # Second execution (cache hit)
        start_time = time.time()
        result2 = await agent.execute_task(instruction)
        time2 = time.time() - start_time
        
        print(f"First execution: {time1:.3f}s")
        print(f"Second execution: {time2:.3f}s")
        if result2.get('cache_stats'):
            print(f"Cache hit rate: {result2['cache_stats']['hit_rate']}")
        
        # Test 2: Batch execution
        print("\n🧪 Test 2: Batch Task Execution")
        print("-" * 40)
        
        batch_tasks = [
            "Send email to alice@example.com about meeting",
            "Upload document.pdf to cloud storage",
            "Schedule meeting 'Team Standup' at 10:00 AM"
        ]
        
        start_time = time.time()
        batch_results = await agent.execute_batch_tasks(batch_tasks)
        batch_time = time.time() - start_time
        
        print(f"Batch execution time: {batch_time:.3f}s")
        print(f"Tasks completed: {len(batch_results)}")
        
        # Test 3: Performance report
        print("\n🧪 Test 3: Performance Report")
        print("-" * 40)
        
        report = agent.get_performance_report()
        
        print("📊 Performance Metrics:")
        for operation, metrics in report['metrics'].items():
            print(f"  {operation}:")
            print(f"    - Count: {metrics['count']}")
            print(f"    - Avg Time: {metrics['avg_time']:.3f}s")
            print(f"    - Total Time: {metrics['total_time']:.3f}s")
        
        if report['cache_stats']:
            print(f"\n💾 Cache Statistics:")
            print(f"  - Hit Rate: {report['cache_stats']['hit_rate']}")
            print(f"  - Hits: {report['cache_stats']['hits']}")
            print(f"  - Misses: {report['cache_stats']['misses']}")
        
        print(f"\n🔌 Circuit Breaker Status:")
        for provider, status in report['circuit_breakers'].items():
            print(f"  {provider}: {status['state']} (failures: {status['failure_count']})")
        
    except Exception as e:
        print(f"\n❌ Performance demo failed: {e}")
    
    finally:
        await agent.cleanup()
        await base_agent.cleanup()
    
    print("\n" + "=" * 60)
    print("Performance demo completed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(performance_demo())
