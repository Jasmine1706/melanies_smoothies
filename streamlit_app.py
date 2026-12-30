import streamlit as st
from snowflake.snowpark.functions import col

# Page configuration
st.set_page_config(
    page_title="Customize Your Smoothie",
    page_icon="🥤"
)

# App title
st.title(":cup_with_straw: Customize Your Smoothie! :cup_with_straw:")

st.write("Choose the fruits you want in your smoothie!")

# Customer name
name_on_order = st.text_input("Name on Smoothie:")

st.write("The name of your smoothie will be:", name_on_order)

# Connect to Snowflake
try:
    cnx = st.connection("snowflake")
    session = cnx.session()

    # Retrieve available fruits
    my_dataframe = (
        session.table("SMOOTHIES.PUBLIC.FRUIT_OPTIONS")
        .select(col("FRUIT_NAME"))
    )

    # Display available fruits
    st.subheader("Available Fruits")
    st.dataframe(my_dataframe.to_pandas(), use_container_width=True)

    # Convert Snowpark DataFrame to Python list
    fruit_names = [
        row["FRUIT_NAME"]
        for row in my_dataframe.collect()
    ]

    # Select ingredients
    ingredients_list = st.multiselect(
        "Choose up to 5 ingredients:",
        fruit_names,
        max_selections=5
    )

    # Submit order
    if st.button("Submit Order"):

        if not name_on_order.strip():
            st.warning("Please enter your name.")

        elif not ingredients_list:
            st.warning("Please select at least one fruit.")

        else:
            ingredients_string = " ".join(ingredients_list)

            # Insert order into Snowflake
            session.sql(
                """
                INSERT INTO SMOOTHIES.PUBLIC.ORDERS
                (INGREDIENTS, NAME_ON_ORDER)
                VALUES (?, ?)
                """,
                params=[
                    ingredients_string,
                    name_on_order.strip()
                ]
            ).collect()

            st.success(
                "Your Smoothie is ordered!",
                icon="✅"
            )

except Exception as e:
    st.error("Unable to connect to Snowflake or process your order.")
    st.exception(e)
