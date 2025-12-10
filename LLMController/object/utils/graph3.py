import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Noto Sans CJK SC', 'SimHei', 'WenQuanYi Zen Hei']
plt.rcParams['axes.unicode_minus'] = False

categories = ['简单任务', '复杂任务']
min_times = [10, 43]
max_times = [15, 80]
thinking_min = 5
thinking_max = 13

plt.figure(figsize=(8, 5))
plt.bar(categories, [max_times[0]-min_times[0], max_times[1]-min_times[1]], bottom=min_times, color=['skyblue', 'orange'], label='任务完成时间区间')
plt.errorbar(['智能体思考过程'], [(thinking_min+thinking_max)/2], yerr=[[((thinking_min+thinking_max)/2)-thinking_min], [thinking_max-((thinking_min+thinking_max)/2)]], fmt='o', color='green', label='智能体思考时间')

plt.ylabel('耗时（秒）')
plt.title('智能体任务完成与思考耗时分布')
plt.legend()
plt.grid(axis='y', linestyle='--', alpha=0.6)
plt.tight_layout()

plt.savefig('response_time_chart.png')
plt.show()