import re

def schedule_edd(tasks, num_ohts=3):
    """
    Executes the EDD (Earliest Due Date) scheduling algorithm.
    """
    # 1. Initialize OHT status dynamically based on num_ohts
    ohts = [{"id": f"OHT{i+1}", "ready_time": 0} for i in range(num_ohts)]
    
    # 2. Extract numeric task ID for stable sorting (e.g., "T10" -> 10)
    def get_task_num(t):
        match = re.search(r'\d+', t["task_id"])
        return int(match.group()) if match else 999999
        
    # Preliminary sort: Force-sorted by Task ID (T1, T2...)
    remaining_tasks = sorted(tasks, key=get_task_num)
    
    schedule_results = []
    
    # 3. Schedule dispatching loop
    while remaining_tasks:
        # Find the OHT with the earliest ready time.
        # Ties are broken by OHT index (OHT1, OHT2, OHT3) due to Python's stable min.
        selected_oht = min(ohts, key=lambda o: o["ready_time"])
        current_time = selected_oht["ready_time"]
        
        # Filter tasks that are ready to execute: ready_time <= OHT's ready_time
        available_tasks = [t for t in remaining_tasks if t["ready_time"] <= current_time]
        
        if available_tasks:
            # EDD rule: In available tasks, select the one with the smallest due_date.
            # Ties are broken by Task ID (because remaining_tasks is already pre-sorted by Task ID).
            selected_task = min(available_tasks, key=lambda t: t["due_date"])
            
            # Dispatch task
            actual_start = current_time
            actual_end = actual_start + selected_task["process_time"]
            tardiness = max(0, actual_end - selected_task["due_date"])
            
            result = {
                "task_id": selected_task["task_id"],
                "lot_id": selected_task["lot_id"],
                "oht_id": selected_oht["id"],
                "ready_time": selected_task["ready_time"],
                "process_time": selected_task["process_time"],
                "actual_start": actual_start,
                "actual_end": actual_end,
                "due_date": selected_task["due_date"],
                "tardiness": tardiness
            }
            
            schedule_results.append(result)
            
            # Update OHT status
            selected_oht["ready_time"] = actual_end
            
            # Remove from queue
            remaining_tasks.remove(selected_task)
            
        else:
            # Poka-Yoke: No task is available yet.
            # "若無可執行任務，則將 OHT 時間推進至下一個最快到達的任務時間。"
            # Find the minimum ready_time among all remaining tasks
            next_arrival_time = min(t["ready_time"] for t in remaining_tasks)
            # Advance this OHT's time to the next task's arrival time
            selected_oht["ready_time"] = next_arrival_time

    # Calculate total tardiness
    total_tardiness = sum(item["tardiness"] for item in schedule_results)
    
    return {
        "schedule": schedule_results,
        "total_tardiness": total_tardiness
    }

def schedule_spt(tasks, num_ohts=3):
    """
    Executes the SPT (Shortest Processing Time) scheduling algorithm.
    """
    # 1. Initialize OHT status dynamically based on num_ohts
    ohts = [{"id": f"OHT{i+1}", "ready_time": 0} for i in range(num_ohts)]
    
    # 2. Extract numeric task ID for stable sorting (e.g., "T10" -> 10)
    def get_task_num(t):
        match = re.search(r'\d+', t["task_id"])
        return int(match.group()) if match else 999999
        
    # Preliminary sort: Force-sorted by Task ID
    remaining_tasks = sorted(tasks, key=get_task_num)
    
    schedule_results = []
    
    # 3. Schedule dispatching loop
    while remaining_tasks:
        # Find the OHT with the earliest ready time.
        selected_oht = min(ohts, key=lambda o: o["ready_time"])
        current_time = selected_oht["ready_time"]
        
        # Filter tasks that are ready to execute: ready_time <= OHT's ready_time
        available_tasks = [t for t in remaining_tasks if t["ready_time"] <= current_time]
        
        if available_tasks:
            # SPT rule: In available tasks, select the one with the smallest process_time.
            selected_task = min(available_tasks, key=lambda t: t["process_time"])
            
            # Dispatch task
            actual_start = current_time
            actual_end = actual_start + selected_task["process_time"]
            tardiness = max(0, actual_end - selected_task["due_date"])
            
            result = {
                "task_id": selected_task["task_id"],
                "lot_id": selected_task["lot_id"],
                "oht_id": selected_oht["id"],
                "ready_time": selected_task["ready_time"],
                "process_time": selected_task["process_time"],
                "actual_start": actual_start,
                "actual_end": actual_end,
                "due_date": selected_task["due_date"],
                "tardiness": tardiness
            }
            
            schedule_results.append(result)
            
            # Update OHT status
            selected_oht["ready_time"] = actual_end
            
            # Remove from queue
            remaining_tasks.remove(selected_task)
            
        else:
            # If no tasks are available, advance OHT time
            next_arrival_time = min(t["ready_time"] for t in remaining_tasks)
            selected_oht["ready_time"] = next_arrival_time

    # Calculate total tardiness
    total_tardiness = sum(item["tardiness"] for item in schedule_results)
    
    return {
        "schedule": schedule_results,
        "total_tardiness": total_tardiness
    }
