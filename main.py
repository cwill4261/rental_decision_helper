# Console interface and shared logic for saving, filtering, and ranking rentals.
from rental import Rental
import math
import json
from dataclasses import asdict
from pathlib import Path

# Keep the shortlist beside the program so both interfaces use the same file.
SAVE_FILE = Path(__file__).with_name("rentals.json")

# Prompt until the user enters a finite number within the allowed range.
def get_number(prompt, number_type=float, minimum=0):
    while True:
        try:
            value = number_type(input(prompt))

            if not math.isfinite(value) or value < minimum:
                print(f"Enter a finite number that is {minimum} or greater.")
                continue

            return value
        except ValueError:
            print("Enter a valid number.")


# Accept short or full yes/no answers for amenity questions.
def get_yes_no(prompt):
    while True:
        answer = input(prompt).strip().lower()

        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False

        print("Enter yes or no.")


# Require a nonblank name so the rental can be identified in the shortlist.
def get_required_text(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("This field cannot be blank.")

# Limit selections to the choices shown on the current menu.
def get_menu_choice(prompt, maximum):
    while True:
        choice = get_number(prompt, int)

        if choice <= maximum:
            return choice

        print(f"Enter a number from 0 to {maximum}.")


# Let the user choose a saved rental and edit individual fields.
def edit_rental(rentals):
    if not rentals:
        print("There are no rentals to edit.")
        return

    print("\nChoose a rental to edit:")
    for number, rental in enumerate(rentals, start=1):
        print(f"{number}. {rental.name}")
    print("0. Cancel")

    choice = get_menu_choice("Rental number: ", len(rentals))

    if choice == 0:
        return

    rental = rentals[choice - 1]

    # Attribute name, display label, input type, minimum value
    fields = [
        ("name", "Property name", str, 0),
        ("monthly_rent", "Monthly rent", float, 0),
        ("monthly_utilities", "Monthly utilities", float, 0),
        ("monthly_parking_fee", "Monthly parking fee", float, 0),
        ("bedrooms", "Bedrooms", int, 0),
        ("bathrooms", "Bathrooms", float, 0),
        ("square_feet", "Square footage", int, 1),
        ("commute_minutes", "Commute time in minutes", int, 0),
        ("pets_allowed", "Pets allowed", bool, 0),
        ("in_unit_laundry", "In-unit laundry", bool, 0),
        ("community_gym", "Community gym", bool, 0),
        ("community_pool", "Community pool", bool, 0),
        ("covered_parking", "Covered parking", bool, 0)
    ]

    while True:
        print(f"\nEditing {rental.name}")

        for number, (attribute, label, data_type, minimum) in enumerate(
            fields, start=1
        ):
            current_value = getattr(rental, attribute)

            if data_type is bool:
                current_value = "Yes" if current_value else "No"

            print(f"{number}. {label}: {current_value}")

        print("0. Finish editing")
        choice = get_menu_choice("Field number: ", len(fields))

        if choice == 0:
            break

        attribute, label, data_type, minimum = fields[choice - 1]

        if data_type is str:
            new_value = get_required_text(f"{label}: ")
        elif data_type is bool:
            new_value = get_yes_no(f"{label}? (yes/no): ")
        else:
            new_value = get_number(
                f"{label}: ", data_type, minimum=minimum
            )

        setattr(rental, attribute, new_value)
        print(f"{label} updated.")


# Write to a temporary file before replacing the saved shortlist.
def save_rentals(rentals):
    data = [asdict(rental) for rental in rentals]

    try:
        temporary_file = SAVE_FILE.with_suffix(".tmp")
        temporary_file.write_text(
            json.dumps(data, indent=4),
            encoding="utf-8"
        )
        temporary_file.replace(SAVE_FILE)
        return True
    except OSError as error:
        print(f"Could not save rentals: {error}")
        return False


# Load saved rentals, distinguishing a new shortlist from a file that failed to load.
def load_rentals():
    if not SAVE_FILE.exists():
        return []

    try:
        data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))

        if not isinstance(data, list):
            raise ValueError("The saved data must be a list.")

        return [Rental(**details) for details in data]

    except (OSError, ValueError, TypeError) as error:
        print(f"Could not load saved rentals: {error}")
        print("Your saved file has not been changed.")
        return None


# Show each rental's costs, dimensions, commute, and amenities together.
def view_rentals(rentals):
    if not rentals:
        print("\nNo rentals have been added yet.")
        return

    print("\nRental Comparison")

    for number, rental in enumerate(rentals, start=1):
        print(f"\n{number}. {rental.name}")
        print(
            f"   {rental.bedrooms} bedrooms | "
            f"{rental.bathrooms:g} bathrooms | "
            f"{rental.square_feet:,} sq ft | "
            f"{rental.commute_minutes} min commute"
        )
        print(
            f"   Rent: ${rental.monthly_rent:,.2f} | "
            f"Utilities: ${rental.monthly_utilities:,.2f} | "
            f"Parking: ${rental.monthly_parking_fee:,.2f}"
        )
        print(
            f"   Estimated monthly total: "
            f"${rental.total_monthly_cost():,.2f}"
        )
        print(
            f"   Pets allowed: {'Yes' if rental.pets_allowed else 'No'} | "
            f"In-unit laundry: {'Yes' if rental.in_unit_laundry else 'No'}"
        )
        print(
            f"   Gym: {'Yes' if rental.community_gym else 'No'} | "
            f"Pool: {'Yes' if rental.community_pool else 'No'} | "
            f"Covered parking: {'Yes' if rental.covered_parking else 'No'}"
        )


# Collect listing details and use them to build a Rental object.
def enter_rental():
    print("\nEnter rental details")

    name = get_required_text("Property name: ")
    monthly_rent = get_number("Monthly rent: ")
    monthly_utilities = get_number("Estimated monthly utilities: ")
    monthly_parking_fee = get_number("Monthly parking fee: ")
    bedrooms = get_number("Bedrooms: ", int)
    bathrooms = get_number("Bathrooms: ")
    square_feet = get_number("Square footage: ", int, minimum=1)
    commute_minutes = get_number("Commute time in minutes: ", int)

    pets_allowed = get_yes_no("Pets allowed? (yes/no): ")
    in_unit_laundry = get_yes_no("In-unit laundry? (yes/no): ")
    community_gym = get_yes_no("Community gym? (yes/no): ")
    community_pool = get_yes_no("Community pool? (yes/no): ")
    covered_parking = get_yes_no("Covered parking? (yes/no): ")

    return Rental(
        name=name,
        monthly_rent=monthly_rent,
        monthly_utilities=monthly_utilities,
        monthly_parking_fee=monthly_parking_fee,
        bedrooms=bedrooms,
        bathrooms=bathrooms,
        square_feet=square_feet,
        commute_minutes=commute_minutes,
        pets_allowed=pets_allowed,
        in_unit_laundry=in_unit_laundry,
        community_gym=community_gym,
        community_pool=community_pool,
        covered_parking=covered_parking
    )


# Allow a blank answer when the renter wants to leave a limit open.
def get_optional_number(prompt, number_type=float, minimum=0):
    while True:
        text = input(prompt).strip()

        if text == "":
            return None

        try:
            value = number_type(text)

            if not math.isfinite(value) or value < minimum:
                print(f"Enter a finite number that is {minimum} or greater.")
                continue

            return value
        except ValueError:
            print("Enter a valid number or press Enter to skip.")


# Collect the budget, size limits, commute limit, and required amenities.
def enter_requirements():
    print("\nSet Rental Requirements")
    print("Press Enter to skip a numeric requirement.")
    print("For amenities, 'no' means the feature is not required.")

    requirements = {
        "maximum_cost": get_optional_number(
            "Maximum total monthly cost: "
        ),
        "minimum_bedrooms": get_optional_number(
            "Minimum bedrooms: ", int
        ),
        "minimum_bathrooms": get_optional_number(
            "Minimum bathrooms: "
        ),
        "minimum_square_feet": get_optional_number(
            "Minimum square footage: ", int, minimum=1
        ),
        "maximum_commute": get_optional_number(
            "Maximum commute in minutes: ", int
        )
    }

    amenities = [
        ("pets_allowed", "Pets allowed"),
        ("in_unit_laundry", "In-unit laundry"),
        ("community_gym", "Community gym"),
        ("community_pool", "Community pool"),
        ("covered_parking", "Covered parking")
    ]

    for attribute, label in amenities:
        requirements[attribute] = get_yes_no(
            f"Require {label.lower()}? (yes/no): "
        )

    return requirements


# Return each reason a rental fails the renter's must-have requirements.
def check_requirements(rental, requirements):
    failures = []

    numeric_checks = [
        (
            "maximum_cost",
            rental.total_monthly_cost(),
            "maximum",
            "Monthly cost exceeds budget"
        ),
        (
            "minimum_bedrooms",
            rental.bedrooms,
            "minimum",
            "Not enough bedrooms"
        ),
        (
            "minimum_bathrooms",
            rental.bathrooms,
            "minimum",
            "Not enough bathrooms"
        ),
        (
            "minimum_square_feet",
            rental.square_feet,
            "minimum",
            "Square footage below minimum"
        ),
        (
            "maximum_commute",
            rental.commute_minutes,
            "maximum",
            "Commute exceeds maximum"
        )
    ]

    for key, actual, limit_type, message in numeric_checks:
        limit = requirements[key]

        if limit is None:
            continue

        if limit_type == "maximum" and actual > limit:
            failures.append(message)
        elif limit_type == "minimum" and actual < limit:
            failures.append(message)

    amenities = [
        ("pets_allowed", "Pets not allowed"),
        ("in_unit_laundry", "No in-unit laundry"),
        ("community_gym", "No community gym"),
        ("community_pool", "No community pool"),
        ("covered_parking", "No covered parking")
    ]

    for attribute, message in amenities:
        if requirements[attribute] and not getattr(rental, attribute):
            failures.append(message)

    return failures


# List qualifying rentals and explain each exclusion.
def show_requirement_results(rentals, requirements):
    if not rentals:
        print("\nNo rentals have been added yet.")
        return

    qualifying = []
    excluded = []

    for rental in rentals:
        failures = check_requirements(rental, requirements)

        if failures:
            excluded.append((rental, failures))
        else:
            qualifying.append(rental)

    print("\nRENTALS MEETING ALL REQUIREMENTS")

    if qualifying:
        view_rentals(qualifying)
    else:
        print("No rentals meet all your requirements.")

    if excluded:
        print("\nRENTALS NOT MEETING REQUIREMENTS")

        for rental, failures in excluded:
            print(f"\n{rental.name}")
            for reason in failures:
                print(f"  - {reason}")

# Collect importance ratings from 0 to 5 with at least one active preference.
def enter_weights():
    print("\nSet Preference Weights")
    print("0 = ignore, 1 = slightly important, 5 = very important")
    print("Type 'cancel' at any prompt to return without changes.")
    print("Lower cost and shorter commute are preferred.")
    print("More bedrooms, bathrooms, and space are preferred.")

    fields = [
        ("monthly_cost", "Lower total monthly cost"),
        ("bedrooms", "More bedrooms"),
        ("bathrooms", "More bathrooms"),
        ("square_feet", "More square footage"),
        ("commute_minutes", "Shorter commute"),
        ("pets_allowed", "Pets allowed"),
        ("in_unit_laundry", "In-unit laundry"),
        ("community_gym", "Community gym"),
        ("community_pool", "Community pool"),
        ("covered_parking", "Covered parking")
    ]

    while True:
        weights = {}

        for attribute, label in fields:
            while True:
                answer = input(
                    f"{label} — weight (0–5), or cancel: "
                ).strip().lower()

                if answer == "cancel":
                    return None

                try:
                    weight = int(answer)

                    if 0 <= weight <= 5:
                        weights[attribute] = weight
                        break

                    print("Enter a whole number from 0 to 5.")
                except ValueError:
                    print("Enter a whole number from 0 to 5, or cancel.")

        if sum(weights.values()) > 0:
            return weights

        print("\nChoose at least one weight greater than zero.")


# Look up the value to score, calculating the monthly total when needed.
def get_preference_value(rental, field):
    if field == "monthly_cost":
        return rental.total_monthly_cost()

    return getattr(rental, field)


# Rank qualifying rentals and keep a breakdown of each preference's contribution.
def rank_rentals(rentals, weights):
    if not rentals:
        return []

    total_weight = sum(weights.values())

    if total_weight == 0:
        return []

    lower_is_better = {"monthly_cost", "commute_minutes"}
    numeric_fields = {
        "monthly_cost",
        "bedrooms",
        "bathrooms",
        "square_feet",
        "commute_minutes"
    }

    ranked = []

    for rental in rentals:
        weighted_total = 0
        details = []

        for field, weight in weights.items():
            if weight == 0:
                continue

            value = get_preference_value(rental, field)

            # Scale numeric values relative to the other qualifying rentals.
            if field in numeric_fields:
                values = [
                    get_preference_value(item, field)
                    for item in rentals
                ]
                lowest = min(values)
                highest = max(values)

                # Give every rental the midpoint when this feature has the same value for all.
                if highest == lowest:
                    score = 50.0
                elif field in lower_is_better:
                    score = 100 * (highest - value) / (highest - lowest)
                else:
                    score = 100 * (value - lowest) / (highest - lowest)
            else:
                score = 100.0 if value else 0.0

            # Use the preference's share of the total weight to calculate its points.
            contribution = score * weight / total_weight
            weighted_total += contribution

            label = field.replace("_", " ").title()
            details.append(
                f"{label}: {score:.1f}/100 × weight {weight} "
                f"= {contribution:.1f} points"
            )

        ranked.append((rental, weighted_total, details))

    return sorted(ranked, key=lambda item: item[1], reverse=True)


# Display ranked rentals with their scores, followed by the reasons for exclusions.
def show_ranked_rentals(rentals, requirements, weights):
    qualifying = []
    excluded = []

    for rental in rentals:
        failures = check_requirements(rental, requirements)

        if failures:
            excluded.append((rental, failures))
        else:
            qualifying.append(rental)

    if not qualifying:
        print("\nNo rentals meet all your requirements.")
    else:
        print("\nRanked Rentals")
        print("Scores compare qualifying rentals in this shortlist.")
        print("Equal numeric values receive 50 points.")
        print("Equal final scores are tied.")

        ranked = rank_rentals(qualifying, weights)
        # Give rentals the same rank when their displayed scores tie.
        previous_score = None
        rank = 0

        for position, (rental, score, details) in enumerate(
            ranked, start=1
        ):
            displayed_score = round(score, 1)

            if displayed_score != previous_score:
                rank = position

            previous_score = displayed_score

            print(f"\n{rank}. {rental.name} — {score:.1f}/100")
            print(
                f"   Monthly total: "
                f"${rental.total_monthly_cost():,.2f}"
            )

            for detail in details:
                print(f"   {detail}")

    if excluded:
        print("\nExcluded Rentals")

        for rental, failures in excluded:
            print(f"{rental.name}: {'; '.join(failures)}")


# Run the console menu with the current shortlist, requirements, and weights.
def main():
    print("Welcome to Rental Decision Helper!")

    rentals = load_rentals()
    requirements = None
    weights = None

    # Stop if loading failed so existing data is not overwritten.
    if rentals is None:
        return

    print(f"Loaded {len(rentals)} rental(s).")

    while True:
        print("\nMain Menu")
        print("1. View and compare rentals")
        print("2. Add a rental")
        print("3. Edit a rental")
        print("4. Set or replace requirements")
        print("5. Check rentals against requirements")
        print("6. Set or replace preference weights")
        print("7. View ranked rentals")
        print("0. Exit")

        choice = get_menu_choice("Choose an option: ", 7)

        if choice == 1:
            view_rentals(rentals)

        elif choice == 2:
            rental = enter_rental()
            rentals.append(rental)

            if save_rentals(rentals):
                print("Rental added and saved.")

        elif choice == 3:
            edit_rental(rentals)

            if save_rentals(rentals):
                print("Rental list saved.")


            print("\nMonthly Cost Comparison")

            for rental in rentals:
                print(
                    f"{rental.name}: "
                    f"${rental.total_monthly_cost():,.2f}"
                )

        elif choice == 4:
            requirements = enter_requirements()
            print("Requirements updated for this session.")

        elif choice == 5:
            if requirements is None:
                print("Choose option 4 to set your requirements first.")
            else:
                show_requirement_results(rentals, requirements)

        elif choice == 6:
            new_weights = enter_weights()

            if new_weights is None:
                print("Selection canceled. Previous weights unchanged.")
            else:
                weights = new_weights
                print("\nPreference weights updated for this session.")

                for field, weight in weights.items():
                    print(
                        f"{field.replace('_', ' ').title()}: {weight}"
                    )

        elif choice == 7:
            if not rentals:
                print("Add a rental first.")
            elif requirements is None:
                print("Choose option 4 to set requirements first.")
            elif weights is None:
                print("Choose option 6 to set preference weights first.")
            else:
                show_ranked_rentals(rentals, requirements, weights)        

        elif choice == 0:
            if save_rentals(rentals):
                print("Rentals saved. Goodbye!")
                break

            print("Your rentals are still available in this session.")


if __name__ == "__main__":
    main()