"""
DSA Concept Diagram Generator

Generates minimalist PNG images showing DSA concepts used in each dashboard tab.
Uses matplotlib for simple, clean visualizations.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import os

# Output directory
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), 'dsa_diagrams')
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Color palette (pastel)
COLORS = {
    'hash_table': '#A5B4FC',    # Light indigo
    'heap': '#C4B5FD',          # Light purple
    'graph': '#99F6E4',         # Light teal
    'sliding_window': '#FDE68A', # Light yellow
    'linked_list': '#FBCFE8',   # Light pink
    'queue': '#A7F3D0',         # Light green
    'bfs_dfs': '#BAE6FD',       # Light blue
    'array': '#FED7AA',         # Light orange
}


def create_tab_diagram(title, dsa_items, output_name):
    """
    Create a minimalist diagram for a tab.
    
    Args:
        title: Tab name
        dsa_items: List of tuples (dsa_name, description, color_key)
        output_name: Output filename
    """
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')
    
    # Title
    ax.text(5, 5.5, title, fontsize=24, fontweight='light', 
            ha='center', va='center', color='#1F2937',
            fontfamily='sans-serif')
    
    # Draw DSA boxes
    num_items = len(dsa_items)
    box_width = 2.5
    box_height = 1.2
    spacing = (10 - num_items * box_width) / (num_items + 1)
    
    for i, (dsa_name, description, color_key) in enumerate(dsa_items):
        x = spacing + i * (box_width + spacing)
        y = 2.5
        
        # Box
        box = FancyBboxPatch(
            (x, y), box_width, box_height,
            boxstyle="round,pad=0.05,rounding_size=0.2",
            facecolor=COLORS.get(color_key, '#E5E7EB'),
            edgecolor='#9CA3AF',
            linewidth=1.5
        )
        ax.add_patch(box)
        
        # DSA Name
        ax.text(x + box_width/2, y + 0.75, dsa_name, 
                fontsize=14, fontweight='medium', ha='center', va='center',
                color='#1F2937', fontfamily='sans-serif')
        
        # Description
        ax.text(x + box_width/2, y + 0.35, description, 
                fontsize=9, ha='center', va='center',
                color='#4B5563', fontfamily='sans-serif')
    
    # Arrow pointing down
    ax.annotate('', xy=(5, 1.2), xytext=(5, 2.3),
                arrowprops=dict(arrowstyle='->', color='#9CA3AF', lw=2))
    
    # Result indicator
    result_box = FancyBboxPatch(
        (3.5, 0.3), 3, 0.8,
        boxstyle="round,pad=0.05,rounding_size=0.15",
        facecolor='#F3F4F6',
        edgecolor='#D1D5DB',
        linewidth=1
    )
    ax.add_patch(result_box)
    ax.text(5, 0.7, "Dashboard Visualization", 
            fontsize=11, ha='center', va='center',
            color='#6B7280', fontfamily='sans-serif')
    
    # Save
    filepath = os.path.join(OUTPUT_DIR, f'{output_name}.png')
    plt.savefig(filepath, dpi=150, bbox_inches='tight', 
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"✓ Generated: {filepath}")
    return filepath


def generate_all_diagrams():
    """Generate diagrams for all tabs."""
    
    diagrams = [
        {
            'title': 'OVERVIEW TAB',
            'items': [
                ('Hash Table', 'Emotion counting', 'hash_table'),
                ('Queue', 'Alert buffering', 'queue'),
            ],
            'output': 'overview_tab'
        },
        {
            'title': 'TRENDS TAB',
            'items': [
                ('Hash Table', 'Hashtag counting O(1)', 'hash_table'),
                ('Max-Heap', 'Top-K extraction', 'heap'),
                ('Linked List', 'Domain trends', 'linked_list'),
            ],
            'output': 'trends_tab'
        },
        {
            'title': 'NETWORK TAB',
            'items': [
                ('Graph', 'Adjacency List', 'graph'),
                ('BFS', 'Community detection', 'bfs_dfs'),
                ('DFS', 'Path exploration', 'bfs_dfs'),
            ],
            'output': 'network_tab'
        },
        {
            'title': 'POSTS TAB',
            'items': [
                ('Linked List', 'Dynamic storage', 'linked_list'),
                ('Hash Table', 'Metadata lookup', 'hash_table'),
            ],
            'output': 'posts_tab'
        },
        {
            'title': 'ALERTS TAB',
            'items': [
                ('Sliding Window', 'Spike detection', 'sliding_window'),
                ('Queue', 'FIFO alert storage', 'queue'),
            ],
            'output': 'alerts_tab'
        },
        {
            'title': 'ANALYTICS TAB',
            'items': [
                ('Sliding Window', 'Rolling avg, Z-score', 'sliding_window'),
                ('Hash Table', 'Emotion aggregation', 'hash_table'),
                ('Array', 'Cumulative counting', 'array'),
            ],
            'output': 'analytics_tab'
        },
        {
            'title': 'RECOMMENDATIONS TAB',
            'items': [
                ('Hash Table', 'User profiles', 'hash_table'),
                ('Max-Heap', 'Top-K items', 'heap'),
                ('Graph + BFS', 'Similar items', 'graph'),
            ],
            'output': 'recommendations_tab'
        },
        {
            'title': 'USERS TAB',
            'items': [
                ('Hash Table', 'User statistics', 'hash_table'),
                ('Linked List', 'Post iteration', 'linked_list'),
            ],
            'output': 'users_tab'
        },
    ]
    
    print("=" * 50)
    print("DSA Concept Diagram Generator")
    print("=" * 50)
    
    generated_files = []
    for diagram in diagrams:
        filepath = create_tab_diagram(
            diagram['title'],
            diagram['items'],
            diagram['output']
        )
        generated_files.append(filepath)
    
    print("\n" + "=" * 50)
    print(f"Generated {len(generated_files)} diagrams in: {OUTPUT_DIR}")
    print("=" * 50)
    
    return generated_files


if __name__ == '__main__':
    generate_all_diagrams()
