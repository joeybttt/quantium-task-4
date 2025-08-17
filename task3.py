import pandas as pd
from dash import Dash, Input, Output, dcc, html
import plotly.graph_objects as go

# Load and combine datasets
df0 = pd.read_csv('C:/Users/HP/Desktop/quantium-starter-repo-main/quantium-starter-repo-main/data/daily_sales_data_0.csv')
df1 = pd.read_csv('C:/Users/HP/Desktop/quantium-starter-repo-main/quantium-starter-repo-main/data/daily_sales_data_1.csv')
df2 = pd.read_csv('C:/Users/HP/Desktop/quantium-starter-repo-main/quantium-starter-repo-main/data/daily_sales_data_2.csv')
df = pd.concat([df0, df1, df2], ignore_index=True)

# Clean and process data
df['date'] = pd.to_datetime(df['date'])
df['price'] = df['price'].replace({r'\$': '', ',': ''}, regex=True).astype(float)
df['quantity'] = df['quantity'].astype(int)
df = df[df['product'] == 'pink morsel']
df['Sales'] = df['quantity'] * df['price']
df['region'] = df['region'].str.lower()

# Aggregate sales by date and region
daily_sales = df.groupby(['date', 'region'])['Sales'].sum().reset_index()

# Merge price into daily_sales
merged = pd.merge(daily_sales, df[['date', 'region', 'price']], on=['date', 'region'], how='left')

# Define app
app = Dash(__name__)

# Layout
app.layout = html.Div([
    html.H1('Soul Foods', style={'font-family': 'Arial', 'padding-left': '10px'}),
    html.H2('Pink Morsel', style={'font-family': 'Arial', 'padding-left': '40px'}),
    dcc.Graph(id='daily-sales-graph', style={'height': '60vh','align-items': 'end', 'background':'white'}),
    html.Div(id='drill-output', style={'padding': '20px', 'font-family': 'Arial'}),
    html.Label('Select Region:', style={'padding-left': "70px"}),
    dcc.RadioItems(
        id='region-selector',
        options=[
            {'label': 'All', 'value': 'all'},
            {'label': 'North', 'value': 'north'},
            {'label': 'South', 'value': 'south'},
            {'label': 'East', 'value': 'east'},
            {'label': 'West', 'value': 'west'}
        ],
        value='all',
        labelStyle={'display': 'inline-block'},
        style={'padding-left': "70px", 'padding-top': '10px', 'font-family': 'Arial', 'font-size': '16px'}
    ),
])

# Callback
@app.callback(
    Output('daily-sales-graph', 'figure'),
    Output('drill-output', 'children'),
    Input('region-selector', 'value'),
    Input('daily-sales-graph', 'clickData')
)
def update_graph(selected_region, clickData):
    fig = go.Figure()
    regions = ['north', 'south', 'east', 'west']
    colour_map = {
        'north': 'blue',
        'south': 'orange',
        'east': 'green',
        'west': 'red'
    }

    if selected_region == 'all':
        for region in regions:
            region_data = merged[merged['region'] == region].sort_values('date')
            fig.add_trace(go.Scatter3d(
                x=region_data['date'],
                y=[region] * len(region_data),
                z=region_data['price'],
                mode='lines+markers',
                marker=dict(size=5, color=colour_map[region]),
                line=dict(width=4, color=colour_map[region]),
                name=region.capitalize()
            ))
    else:
        region_data = merged[merged['region'] == selected_region].sort_values('date')
        fig.add_trace(go.Scatter3d(
            x=region_data['date'],
            y=[selected_region] * len(region_data),
            z=region_data['price'],
            mode='lines+markers',
            marker=dict(size=5, color=colour_map[selected_region]),
            line=dict(width=4, color=colour_map[selected_region]),
            name=selected_region.capitalize()
        ))

    fig.update_layout(
        title='3D Zigzag Daily Price Trend by Region',
        scene=dict(
            xaxis_title='Date',
            yaxis_title='Region',
            zaxis_title='Price',
        ),
        margin=dict(l=0, r=0, b=0, t=40)
    )

    # Drill-through logic
    drill_info = ""
    if clickData:
        clicked_date = pd.to_datetime(clickData['points'][0]['x'])
        clicked_year = clicked_date.year
        year_data = df[df['date'].dt.year == clicked_year]
        total_sales = year_data['Sales'].sum()
        avg_price = year_data['price'].mean()

        drill_info = html.Div([
            html.H3(f'Drill-through: {clicked_year}'),
            html.P(f'Total Sales: ${total_sales:,.2f}'),
            html.P(f'Average Price: ${avg_price:.2f}')
        ])

    return fig, drill_info

# Run app
if __name__ == '__main__':
    app.run(debug=True)
