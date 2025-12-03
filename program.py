import random
import numpy as np
import plotext as plt

activities = [
    "SLA101A", "SLA101B", "SLA191A", "SLA191B", "SLA201", "SLA291", "SLA303", "SLA304", "SLA394", "SLA449", "SLA451"
]

enrollments = {
    "SLA101A" : 40,
    "SLA101B" : 35,
    "SLA191A" : 45,
    "SLA191B" : 40,
    "SLA201" : 60,
    "SLA291" : 50,
    "SLA303" : 25,
    "SLA304" : 20,
    "SLA394" : 15,
    "SLA449" : 30,
    "SLA451" : 90
}

# Room Number and Occupancy
rooms = {
    "Beach 201" : 18,
    "Beach 301" : 25,
    "Frank 119" : 95,
    "Loft 206" : 55,
    "Loft 310" : 48,
    "James 325" : 110,
    "Roman 201" : 40,
    "Roman 216" : 80,
    "Slater 003": 32,
}

times = ["10 AM", "11 AM", "12 PM", "1 PM", "2 PM", "3 PM"]

facilitators = ["Glen", "Banks", "Zeldin", "Lock", "Singer", "Richards", "Uther", "Shaw", "Tyler", "Numen"]

preferred_facilitators = {
    "SLA101A" : ["Glen", "Lock", "Banks"],
    "SLA101B" : ["Glen", "Lock", "Banks"],
    "SLA191A" : ["Glen", "Lock", "Banks"],
    "SLA191B" : ["Glen", "Lock", "Banks"],
    "SLA201" : ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
    "SLA291" : ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
    "SLA303" : ["Glen", "Zeldin"],
    "SLA304" : ["Singer", "Uther"],
    "SLA394" : ["Tyler", "Singer"],
    "SLA449" : ["Tyler", "Zeldin", "Uther"],
    "SLA451" : ["Lock", "Banks", "Zeldin"],
}

other_facilitators = {
    "SLA101A" : ["Numen", "Richards", "Shaw", "Singer"],
    "SLA101B" : ["Numen", "Richards", "Shaw", "Singer"],
    "SLA191A" : ["Numen", "Richards", "Shaw", "Singer"],
    "SLA191B" : ["Numen", "Richards", "Shaw", "Singer"],
    "SLA201" : ["Richards", "Uther", "Shaw"],
    "SLA291" : ["Richards", "Uther", "Shaw"],
    "SLA303" : ["Banks"],
    "SLA304" : ["Richards"],
    "SLA394" : ["Richards", "Zeldin"],
    "SLA449" : ["Zeldin", "Shaw"],
    "SLA451" : ["Tyler", "Singer", "Shaw", "Glen"],
}

""" HELPER FUNCTIONS """
def get_time_index(time_str):
    """Convert '10 AM' to index 0, '11 AM' to 1, etc."""
    return times.index(time_str)

def are_consecutive(time1, time2):
    """Check if two times are back-to-back"""
    idx1 = get_time_index(time1)
    idx2 = get_time_index(time2)
    return abs(idx1 - idx2) == 1

def print_schedule(schedule, filename, order_by = "activity", show_all = True):
    """ Prints schedule to output file """
    with open(filename, 'w') as f:
        f.write("OPTIMIZED ACTIVITY SCHEDULE\n")
        f.write(f"\nFinal Fitness Score: {schedule.calculate_fitness():.2f}\n")
        f.write("=" * 80 + "\n")

        activities_to_show = activities if show_all else activities[:6]

        # Order by time
        if order_by == "time":
            for time in times:
                f.write(f"{time}:\n")
                for activity in activities_to_show:
                    assign = schedule.assignments[activity]
                    if assign["time"] == time:
                        f.write(f"{activity:10} | {assign['room']:15} | {assign['facilitator']:10}\n") 
                f.write("-" * 80 + "\n")
        # Order by activity
        else:
            f.write(f"{'Activity':10} | {'Room':15} | {'Time':10} | {'Facilitator':10}\n")
            f.write("-" * 80 + "\n")
            for activity in activities_to_show:
                assign = schedule.assignments[activity]
                f.write(f"{activity:10} | {assign['room']:15} | {assign['time']:10} | {assign['facilitator']:10}\n")
        
        # Add constraint violations
        violations = schedule.get_constraint_violations()
        f.write("\n" + "=" * 80 + "\n")
        f.write("CONSTRAINT VIOLATIONS:\n")
        f.write("-" * 80 + "\n")
        f.write(f"Room Conflicts: {violations['room_conflicts']}\n")
        f.write(f"Facilitator Overload: {violations['facilitator_conflicts']}\n")
        f.write(f"Room Size Violations: {violations['room_size_violations']}\n")
        f.write(f"Special Rule Violations: {violations['special_rule_violations']}\n")

def export_fitness_to_csv(best_history, avg_history, worst_history, filename):
    """Export fitness history to CSV"""
    with open(filename, 'w') as f:
        f.write("Generation,Best,Average,Worst\n")
        for i in range(len(best_history)):
            f.write(f"{i},{best_history[i]:.4f},{avg_history[i]:.4f},{worst_history[i]:.4f}\n")

class Schedule:
    def __init__(self):
        self.assignments = {}
        self.fitness_cache = None
        for activity in activities:                         # Randomly Selected...
            room = random.choice(list(rooms.keys()))        # Room Name
            time = random.choice(times)                     # Time
            facilitator = random.choice(facilitators)       # Facilitaor
            self.assignments[activity] = {
                "room" : room,
                "time" : time,
                "facilitator" : facilitator
            }

    def calculate_fitness(self):
        if self.fitness_cache is not None:
            return self.fitness_cache

        fitness = 0

        # Count facilitator loads & times
        fac_times = {f: {t: 0 for t in times} for f in facilitators}
        fac_total = {f: 0 for f in facilitators}

        for act in activities:
            fac = self.assignments[act]["facilitator"]
            t = self.assignments[act]["time"]
            fac_times[fac][t] += 1
            fac_total[fac] += 1

        # Acitivity Fitness
        for act in activities:
            assign = self.assignments[act]
            room = assign["room"]
            time = assign["time"]
            fac = assign["facilitator"]

            enrollment = enrollments[act]
            capacity = rooms[room]

            # Room size scoring (correct order)
            if enrollment > capacity:
                fitness -= 0.5
            elif capacity > 3 * enrollment:
                fitness -= 0.4
            elif capacity > 1.5 * enrollment:
                fitness -= 0.2
            else:
                fitness += 0.3

            # Facilitator preference scoring
            if fac in preferred_facilitators[act]:
                fitness += 0.5
            elif fac in other_facilitators[act]:
                fitness += 0.2
            else:
                fitness -= 0.1

            # Per-time-slot conflict scoring
            if fac_times[fac][time] == 1:
                fitness += 0.2
            else:
                fitness -= 0.2

        # Room Conflicts
        for i in range(len(activities)):
            for j in range(i + 1, len(activities)):
                a1, a2 = activities[i], activities[j]
                r1, t1 = self.assignments[a1]["room"], self.assignments[a1]["time"]
                r2, t2 = self.assignments[a2]["room"], self.assignments[a2]["time"]
                if r1 == r2 and t1 == t2:
                    fitness -= 0.5

        # Facilitator Load
        for fac in facilitators:
            total = fac_total[fac]
            if total > 4:
                fitness -= 0.5
            elif total < 3:
                # Tyler exception
                if not (fac == "Tyler" and total < 2):
                    fitness -= 0.4

        # Consecutive Time slOTS
        roman_beach = {"Roman 201", "Roman 216", "Beach 201", "Beach 301"}

        def add_fac_consecutive_rules(a1, a2):
            nonlocal fitness

            t1 = self.assignments[a1]["time"]
            t2 = self.assignments[a2]["time"]
            r1 = self.assignments[a1]["room"]
            r2 = self.assignments[a2]["room"]

            idx1 = get_time_index(t1)
            idx2 = get_time_index(t2)

            # consecutive (ex. 10 - 11)
            if abs(idx1 - idx2) == 1:
                fitness += 0.5
                if (r1 in roman_beach) != (r2 in roman_beach):
                    fitness -= 0.4

            # separated by 1 hour
            if abs(idx1 - idx2) == 2:
                fitness += 0.25

            # same time slot
            if t1 == t2:
                fitness -= 0.25

        # consecutive-rules to A/B class pairs
        pairs = [
            ("SLA101A", "SLA101B"),
            ("SLA191A", "SLA191B"),
            ("SLA101A", "SLA191A"),
            ("SLA101A", "SLA191B"),
            ("SLA101B", "SLA191A"),
            ("SLA101B", "SLA191B"),
        ]

        # SLA-only special rules
        # 4+ hour separation
        if abs(get_time_index(self.assignments["SLA101A"]["time"]) -
            get_time_index(self.assignments["SLA101B"]["time"])) > 4:
            fitness += 0.5
        if self.assignments["SLA101A"]["time"] == self.assignments["SLA101B"]["time"]:
            fitness -= 0.5

        if abs(get_time_index(self.assignments["SLA191A"]["time"]) -
            get_time_index(self.assignments["SLA191B"]["time"])) > 4:
            fitness += 0.5
        if self.assignments["SLA191A"]["time"] == self.assignments["SLA191B"]["time"]:
            fitness -= 0.5

        # Apply pair scoring
        for p in pairs:
            add_fac_consecutive_rules(p[0], p[1])

        # General facilitator consecutive-slot rules
        for fac in facilitators:
            acts = [a for a in activities if self.assignments[a]["facilitator"] == fac]
            for i in range(len(acts)):
                for j in range(i + 1, len(acts)):
                    add_fac_consecutive_rules(acts[i], acts[j])

        self.fitness_cache = fitness
        return fitness
    
    def invalidate_cache(self):
        self.fitness_cache = None
    
    def get_constraint_violations(self):
        """ Counts different types of constraint violations in schedule for report """
        violations = {
            "room_conflicts": 0,
            "facilitator_conflicts": 0,
            "room_size_violations": 0,
            "special_rule_violations": 0
        }

        # --- Counters ---
        # Room Conflicts
        for i in range(len(activities)):
            for j in range(i + 1, len(activities)):
                activity1 = activities[i]
                activity2 = activities[j]
                room1 = self.assignments[activity1]["room"]
                time1 = self.assignments[activity1]["time"]
                room2 = self.assignments[activity2]["room"]
                time2 = self.assignments[activity2]["time"]

                if (room1 == room2) and (time1 == time2):
                    violations["room_conflicts"] += 1

        # Facilitator Conflicts
        facilitator_schedule = {}
        for facilitator in facilitators:
            facilitator_schedule[facilitator] = {}
            for time in times:
                facilitator_schedule[facilitator][time] = 0
        
        for activity in activities:
            fac = self.assignments[activity]["facilitator"]
            time = self.assignments[activity]["time"]
            facilitator_schedule[fac][time] += 1
        
        for fac in facilitators:
            for time in times:
                if facilitator_schedule[fac][time] > 1:
                    violations["facilitator_conflicts"] += 1

        # Room Size Violations
        for activity in activities:
            enrollment = enrollments[activity]
            capacity = rooms[self.assignments[activity]["room"]]
            if enrollment > capacity or capacity > 3 * enrollment:
                violations["room_size_violations"] += 1
 
        # Special Rule Violations
        if self.assignments["SLA101A"]["time"] == self.assignments["SLA101B"]["time"]:
            violations["special_rule_violations"] += 1
        if self.assignments["SLA191A"]["time"] == self.assignments["SLA191B"]["time"]:
            violations["special_rule_violations"] += 1
        
        return violations

""" GENETIC ALGORITHM FUNCTIONS """
def crossover(parent1, parent2):
    """Create a child schedule by combining two parents"""
    child = Schedule.__new__(Schedule)  # Create empty schedule
    child.assignments = {}
    child.fitness_cache = None
    
    for activity in activities:
        # Randomly pick from parent1 or parent2
        if random.random() < 0.5:
            child.assignments[activity] = parent1.assignments[activity].copy()
        else:
            child.assignments[activity] = parent2.assignments[activity].copy()
    return child

def mutate(schedule, mutation_rate):
    """Randomly mutate parts of a schedule"""
    for activity in activities:
        if random.random() < mutation_rate:
            # Randomly pick what to mutate: room, time, or facilitator
            mutation_type = random.choice(["room", "time", "facilitator"])
            
            if mutation_type == "room":
                schedule.assignments[activity]["room"] = random.choice(list(rooms.keys()))
            elif mutation_type == "time":
                schedule.assignments[activity]["time"] = random.choice(times)
            elif mutation_type == "facilitator":
                schedule.assignments[activity]["facilitator"] = random.choice(facilitators)

    schedule.invalidate_cache()

def softmax_selection(population):
    """Select a schedule from population using softmax probabilities """
    # Get all fitness scores
    fitness_scores = np.array([schedule.calculate_fitness() for schedule in population])
    
    # Shift scores to be positive (softmax works better with positive values)
    fitness_scores = fitness_scores - np.min(fitness_scores) + 1
    
    # Calculate softmax probabilities
    exp_scores = np.exp(fitness_scores / 10)  # prevent overflow
    probabilities = exp_scores / np.sum(exp_scores)
    
    # Select one schedule based on probabilities
    selected_index = np.random.choice(len(population), p=probabilities)
    return population[selected_index]

def run_genetic_algorithm(population_size, generations, mutation_rate):
    """Run the genetic algorithm"""
    
    # Track history for plotting
    best_fitness_history = []
    avg_fitness_history = []
    worst_fitness_history = []
    mutation_rate_history = []
    
    print(f"Creating initial population of {population_size} schedules...")
    population = [Schedule() for _ in range(population_size)]
    
    generation = 0
    prev_avg_fitness = float('-inf')
    current_mutation_rate = mutation_rate
    
    while generation < generations:
        # Calculate fitness for all schedules
        fitness_scores = [schedule.calculate_fitness() for schedule in population]
        
        # Track statistics
        best_fitness = max(fitness_scores)
        avg_fitness = sum(fitness_scores) / len(fitness_scores)
        worst_fitness = min(fitness_scores)
        
        best_fitness_history.append(best_fitness)
        avg_fitness_history.append(avg_fitness)
        worst_fitness_history.append(worst_fitness)
        mutation_rate_history.append(current_mutation_rate)
        
        # Calculate improvement percentage
        if generation > 0:
            improvement = ((avg_fitness - prev_avg_fitness) / abs(prev_avg_fitness)) * 100 if prev_avg_fitness != 0 else 0
        else:
            improvement = 0

        # PRINTS FITNESS MARTIX
        print(f"\n{'='*60}")
        print(f"GENERATION {generation} - FITNESS MATRIX")
        print(f"{'='*60}")
        print(f"Best Fitness:       {best_fitness:.4f}")
        print(f"Average Fitness:    {avg_fitness:.4f}")
        print(f"Worst Fitness:      {worst_fitness:.4f}")
        print(f"Gen % Improvement:  {improvement:.4f}%")
        print(f"Mutation Rate:      {current_mutation_rate:.6f}")
        print(f"{'='*60}")

        # Check stopping condition (improvement < 1%)
        if generation >= 100 and improvement < 1.0:
            print(f"Stopping: Improvement ({improvement:.2f}%) < 1%")
            break
        
        prev_avg_fitness = avg_fitness
        
        next_generation = []

        # ELITISMN
        elite_count = 10
        best_indices = sorted(range(len(fitness_scores)), 
                            key=lambda i: fitness_scores[i], 
                            reverse=True)[:elite_count]
        elites = [population[i] for i in best_indices]
        
        for _ in range(population_size - elite_count):
            # Select two parents
            parent1 = softmax_selection(population)
            parent2 = softmax_selection(population)
            # Create child through crossover
            child = crossover(parent1, parent2)
            # Mutate child
            mutate(child, current_mutation_rate)
            # Add as elite
            next_generation.append(child)

        next_generation.extend(elites)
        
        # Replace old population with new generation
        population = next_generation
        generation += 1
    
    # Find and return best schedule from final generation
    fitness_scores = [schedule.calculate_fitness() for schedule in population]
    best_index = fitness_scores.index(max(fitness_scores))
    best_schedule = population[best_index]
    
    return best_schedule, best_fitness_history, avg_fitness_history, worst_fitness_history, mutation_rate_history


if __name__ == "__main__":
    # Run the genetic algorithm
    best_schedule, best_history, avg_history, worst_history, mr_history = run_genetic_algorithm(
        population_size = int(input("Enter population size: ")),
        generations = int(input("Enter # of generations: ")),
        mutation_rate = float(input("Enter mutation rate: "))
    )

    print(f"Total Generations: {len(best_history)}")
    
    # Print violations
    violations = best_schedule.get_constraint_violations()
    print("\nConstraint Violations:")
    print(f"Room Conflicts: {violations['room_conflicts']}")
    print(f"Facilitator Overload: {violations['facilitator_conflicts']}")
    print(f"Room Size Violations: {violations['room_size_violations']}")
    print(f"Special Rule Violations: {violations['special_rule_violations']}")
    
    """ RESULT OUTPUT"""
    # Print schedule to console
    print("\n" + "="*80)
    print("BEST SCHEDULE:")
    print("="*80)
    print(f"{'Activity':10} | {'Room':15} | {'Time':10} | {'Facilitator':10}")
    print("-"*80)
    for activity in activities:
        assign = best_schedule.assignments[activity]
        print(f"{activity:10} | {assign['room']:10} | {assign['time']:10} | {assign['facilitator']:10}")
    
    # Export to files
    print("EXPORTING RESULTS...")
    # Export schedule ordered by activity
    print_schedule(best_schedule, "schedule_output.txt", order_by="activity", show_all=True)
    print("Schedule exported to: schedule_output.txt")
    
    # Export schedule ordered by time
    print_schedule(best_schedule, "schedule_by_time.txt", order_by="time", show_all=True)
    print("Schedule (by time) exported to: schedule_by_time.txt")
    
    # Export fitness history to CSV
    export_fitness_to_csv(best_history, avg_history, worst_history, "fitness_history.csv")
    print("Fitness history exported to: fitness_history.csv")

    # Plot fitness history (plotly)
    print("\n=== FITNESS OVER GENERATIONS ===")
    plt.plot(best_history, label="Best")
    plt.plot(avg_history, label="Average")
    plt.plot(worst_history, label="Worst")
    plt.title("Fitness Over Generations")
    plt.xlabel("Generation")
    plt.ylabel("Fitness Score")
    plt.show()