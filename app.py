import streamlit as st

from gurobipy import *

import pandas as pd
import numpy as np

import folium
from streamlit_folium import st_folium


# -----------------------------------
# TITLE
# -----------------------------------

st.title("Multi Vehicle Route Optimization")

st.write(
    "Upload customer dataset and optimize delivery routes."
)


# -----------------------------------
# FILE UPLOAD
# -----------------------------------

uploaded_file = st.file_uploader(
    "Upload CSV File",
    type=['csv']
)


# -----------------------------------
# SIDEBAR PARAMETERS
# -----------------------------------

K = st.sidebar.number_input(
    "Number of Trucks",
    min_value=1,
    max_value=10,
    value=3
)

Q = st.sidebar.number_input(
    "Truck Capacity",
    min_value=1,
    max_value=100,
    value=15
)


# -----------------------------------
# PROCESS FILE
# -----------------------------------

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

    st.subheader("Dataset")

    st.dataframe(df)

    MAX_CUSTOMERS = 12

    if len(df) - 1 > MAX_CUSTOMERS:
      st.error(
        f"Maximum {MAX_CUSTOMERS} customers allowed for current Gurobi license."
      )

      st.stop()


    # -----------------------------
    # CREATE DATA
    # -----------------------------

    xc = dict(zip(df.id, df.lon))

    yc = dict(zip(df.id, df.lat))

    q = dict(zip(df.id, df.demand))


    N = [i for i in df.id if i != 0]

    V = [0] + N

    A = [(i,j) for i in V for j in V if i != j]

    vehicles = range(K)


    # -----------------------------
    # DISTANCES
    # -----------------------------

    c = {

        (i,j): np.hypot(
            xc[i] - xc[j],
            yc[i] - yc[j]
        )

        for i,j in A
    }


    # -----------------------------
    # MODEL
    # -----------------------------

    mdl = Model("VRP")


    x = mdl.addVars(
        A,
        vehicles,
        vtype=GRB.BINARY
    )


    u = mdl.addVars(
        N,
        vehicles,
        vtype=GRB.CONTINUOUS
    )


    # -----------------------------
    # OBJECTIVE
    # -----------------------------

    mdl.setObjective(

        quicksum(

            c[i,j] * x[i,j,k]

            for i,j in A
            for k in vehicles

        ),

        GRB.MINIMIZE
    )


    # -----------------------------
    # CUSTOMER VISITS
    # -----------------------------

    mdl.addConstrs(

        quicksum(

            x[i,j,k]

            for j in V if j != i
            for k in vehicles

        ) == 1

        for i in N
    )


    # -----------------------------
    # FLOW CONSERVATION
    # -----------------------------

    mdl.addConstrs(

        quicksum(

            x[i,j,k]

            for j in V if j != i

        )

        ==

        quicksum(

            x[j,i,k]

            for j in V if j != i

        )

        for i in N
        for k in vehicles
    )


    # -----------------------------
    # DEPOT
    # -----------------------------

    mdl.addConstrs(

        quicksum(

            x[0,j,k]

            for j in N

        ) == 1

        for k in vehicles
    )


    mdl.addConstrs(

        quicksum(

            x[i,0,k]

            for i in N

        ) == 1

        for k in vehicles
    )


    # -----------------------------
    # MTZ
    # -----------------------------

    mdl.addConstrs(

        (

            u[i,k]
            + q[j]

            - Q * (1 - x[i,j,k])

            <=

            u[j,k]

        )

        for i,j in A
        for k in vehicles

        if i != 0 and j != 0
    )


    mdl.addConstrs(

        u[i,k] >= q[i]

        for i in N
        for k in vehicles
    )


    mdl.addConstrs(

        u[i,k] <= Q

        for i in N
        for k in vehicles
    )


    # -----------------------------
    # SOLVER SETTINGS
    # -----------------------------

    mdl.setParam('OutputFlag', 0)

    mdl.setParam('TimeLimit', 40)

    mdl.setParam('MIPFocus', 1)


    # -----------------------------
    # OPTIMIZE
    # -----------------------------

    mdl.optimize()


    # -----------------------------
    # RESULTS
    # -----------------------------

    if mdl.SolCount > 0:

        active_arcs = {

            k: [

                (i,j)

                for i,j in A

                if x[i,j,k].X > 0.99

            ]

            for k in vehicles
        }


        # -------------------------
        # ANALYTICS
        # -------------------------

        st.subheader("Optimization Summary")

        st.write(
            f"Total Distance: {mdl.objVal:.2f}"
        )


        # -------------------------
        # MAP
        # -------------------------

        m = folium.Map(

            location=[yc[0], xc[0]],

            zoom_start=11
        )

        colors = [

          'red',
          'blue',
          'green',
          'purple',
          'orange',
          'black',
          'pink',
          'cadetblue',
          'darkred',
          'lightgreen'
        ]


        # depot
        folium.Marker(

            [yc[0], xc[0]],

            popup='Depot',

            icon=folium.Icon(
                color='black',
                icon='home'
            )

        ).add_to(m)


        # customers
        for i in N:

            folium.Marker(

                [yc[i], xc[i]],

                popup=f'Customer {i}',

                tooltip=f'C{i}',

                icon=folium.Icon(
                    color='blue'
                )

            ).add_to(m)


        # routes
        for k in vehicles:

            for i,j in active_arcs[k]:

                folium.PolyLine(

                    locations=[
                        [yc[i], xc[i]],
                        [yc[j], xc[j]]
                    ],

                    color=colors[k % len(colors)],

                    weight=5,

                    popup=f'Truck {k}'

                ).add_to(m)


        st_folium(m, width=1000)

    else:

        st.error("No feasible solution found.")