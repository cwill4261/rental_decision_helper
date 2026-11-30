# Rental Decision Helper

Cole Williams · MSBA 270 · University of the Pacific

A renter who has already found a few apartments still has to decide which ones they can afford and what they are willing to trade for more space or a shorter commute. Rental Decision Helper puts the estimated monthly cost next to each property's features, filters the shortlist by must-haves, and ranks the remaining options using the renter's priorities. For example, a renter with a $2,500 monthly budget might shortlist Palms Crossing because its advertised rent is $2,500. Once the renter includes $150 in utilities and $50 for parking, the monthly total reaches $2,700. The app shows why the property is $200 over budget before the renter spends time comparing its amenities.

## Run the app

Tested on Windows with Python 3.12.10. The desktop interface uses Tkinter. All dependencies are part of the Python standard library. Download or clone the repository, keep `gui.py`, `main.py`, `rental.py`, and `rentals.json` together, and open a terminal in that folder.

```sh
python gui.py
```

The window opens to **Your Rental Shortlist** with two fictional properties. For the text-menu version, run `python main.py` in the same folder. If your Python installation lacks Tkinter, the text menu works independently of it.

## Try it with your own priorities

1. Review the two listings. The monthly total includes rent, estimated utilities, and the monthly parking fee. Use **Add Rental** to enter another listing, or select a row and choose **Edit Selected** or **Delete Selected**. These actions update the local sample file.
2. Choose **Set Requirements**. Enter a maximum monthly total or other limits and check any required amenities. A blank numeric field leaves that limit open. Select **Apply** even if you have no must-haves. **Check Requirements** shows which listings qualify and why others were excluded.
3. Choose **Set Weights**. Give each preference a whole number from 0 (ignore) to 5 (very important). Choose at least one positive weight, then select **Apply**.
4. Choose **Rank Rentals** to see each qualifying property's total score out of 100, monthly cost breakdown, bedrooms, bathrooms, square footage, commute, pet policy, and amenities. Excluded properties include the reason they missed a requirement.
5. Choose **Save printable shortlist** to save the comparison as an HTML file. It opens in your browser, where **Print / Save as PDF** lets you print a copy or save a PDF to share.

**Try it with the included rentals.** In **Set Requirements**, leave the limits blank and the required amenities unchecked, then select **Apply**. In **Set Weights**, give monthly cost a 5 and square footage a 1. Leave the other weights at 0. Oak Landing should rank first with 83.3 points. Reverse those two weights and rank again. Palms Crossing should now rank first with 83.3 points.

Rental records persist between sessions. Reopening the app resets the requirements and weights.

### Peer review and follow-up

A peer tested the Rental Decision Helper. After the session, I focused on how a renter would read the ranked results and share them with someone else. The original results showed a separate calculation for every weighted feature, which made it hard to scan the properties side by side.

| What I changed | Result |
| --- | --- |
| Simplified the ranked shortlist | Each qualifying rental shows one total score out of 100, followed by its monthly costs, size, commute, pet policy, and amenities. |
| Added a printable comparison | The renter can save the shortlist as an HTML file and use the browser to print it or save a PDF to share. |
| Ran the updated version | I ran the revised program after making the changes, and it appeared to work as intended. |

## How the ranking works

Requirements determine eligibility. For example, a rental exactly at the maximum budget qualifies. Weights then determine the order among qualifying rentals. Lower cost and shorter commute earn higher scores. More bedrooms, bathrooms, and square footage earn higher scores. For each numeric preference, the best and worst values in the qualifying shortlist earn 100 and 0, with intermediate values scaled between them. Identical numeric values earn 50 each. A selected amenity earns 100 when present and 0 when absent.

The final score is the sum of each preference score multiplied by its weight, divided by the sum of the weights. With only cost and space weighted, Oak Landing can win on price while Palms Crossing can win on space. Equal displayed scores share a rank. Adding a rental or changing a requirement can change the range of values and therefore the scores.

## Development tests

These checks ran on November 28, 2026, on a separate copy of the two sample listings with Python 3.12.10. Ranking checks used the same Python function as the GUI. The invalid-input checks used the GUI form buttons. For the three weight tests, both rentals qualified and all other weights were zero.

| Check | Expected | Observed |
| --- | --- | --- |
| Start the GUI with the sample file | Two listings load with monthly totals equal to rent + utilities + parking | Passed. Oak Landing was $1,625 ($1,500 + $100 + $25). Palms Crossing was $2,700 ($2,500 + $150 + $50). |
| Weight cost 5 and square footage 1 | The cheaper listing wins with 5/6 of the possible points | Passed. Oak Landing 83.3, Palms Crossing 16.7. |
| Weight cost 1 and square footage 5 | The larger listing wins with 5/6 of the possible points | Passed. Palms Crossing 83.3, Oak Landing 16.7. |
| Weight cost and square footage 3 each | Each listing wins one equally weighted preference | Passed. Both scored 50.0. |
| Set the maximum monthly total to $2,000, then to exactly $1,625 | Only Oak Landing qualifies at either limit | Passed. Palms Crossing exceeded the budget in both runs. |
| Edit Oak Landing, enter 0 square feet, and select **Save Rental** | Reject the entry and preserve the saved listing | Passed. The form required at least 1 square foot. Oak Landing kept its original 950 square feet and the saved file was unchanged. |
| Apply all-zero preference weights | Prompt for a positive weight | Passed. The GUI displayed “At least one weight must be greater than zero.” |
| Save both rentals and reload the file | Both records retain all field values | Passed. The reloaded records matched the originals. |
| Run the console, choose 1, then 0 | Display both rentals and exit | Passed. Both names appeared and the program exited successfully. |

## Skills you can gain from this project

After completing the walkthrough and reviewing the code, you should be able to:

- Use a Python class to represent a rental and calculate its total monthly cost from rent, utilities, and parking.
- Separate must-have requirements from weighted preferences by filtering out rentals that exceed a limit before scoring the remaining options.
- Test a weighted ranking by predicting which sample rental should win, reversing the cost and square-footage weights, and checking the result.
- Trace how the app saves a rental to JSON and loads it back into the shortlist the next time the program opens.

The table below shows where to find each concept in the code.

| Concept | Where to look | How the app uses it |
| --- | --- | --- |
| Classes and objects | `rental.py` → `Rental`, `total_monthly_cost()` | Each rental holds its own costs, dimensions, and amenities. Both interfaces use the same method to calculate monthly cost. |
| Dictionaries, loops, and conditionals | `main.py` → `check_requirements()`, `rank_rentals()` | The program checks each must-have, collects exclusion reasons, and applies the renter's chosen weights to eligible properties. |
| Exception handling | `gui.py` → `RentalApp.add_rental()`; `main.py` → `load_rentals()` | The form catches invalid numeric entries. The loader reports unreadable or malformed files so the user can address the problem. |
| File input and output | `main.py` → `save_rentals()`, `load_rentals()` | The program converts rental objects to JSON and recreates them when the shortlist is reopened. |

## Data and limitations

`rentals.json` contains manually entered, fictional listings for development and demonstration. Costs and commute times are estimates supplied by the user. The monthly calculation covers rent, utilities, and parking. Deposits and other upfront costs from the original outline are outside this version. The desktop GUI was completed as a stretch goal. Storage uses a local JSON file. Database integration, automatic listing collection, and rent-versus-buy analysis remain outside the current release.

## AI use and development decisions

ChatGPT assisted with planning, Python implementation and debugging, test design, and drafting this README. The application itself runs locally using Python. The log draws on the **Project Ideas Brainstorming** conversation and the subsequent project review. Quotation marks in the prompt column identify exact excerpts. Other entries summarize the request.

| Task and prompt | Decision or change | How it was checked |
| --- | --- | --- |
| Scope the first release. Discuss what a renter needs to compare and which features can wait. | The first version centers on rental entry, requirements, and weighted ranking. The GUI was added after the console version. | The outline supplies the intended user and goals. Both interfaces were run with the sample listings. |
| Simplify the comparison. Show monthly costs and the other property details together. | The console's **View and compare rentals** option and the GUI shortlist place monthly totals alongside bedrooms, bathrooms, square footage, and commute. | The console comparison displayed both listings. The calculated monthly totals were checked against the sample inputs. |
| Debug the GUI loading the saved shortlist. The development chat included the GUI initialization code and diagnostic prints for the save path and file existence. | The GUI loads the same JSON file as the console. | Cole confirmed the display in the development chat. A later startup check loaded both sample listings. |
| Investigate unexpected ties. “okay the ranked results show that the two properties have the same points even after i manipulate the weights” | The ranking keeps legitimate ties. Cost and square footage were chosen for a controlled test because the two rentals differ on those fields. | Reversing the 5-to-1 weights reversed the winner. Equal weights gave each rental 50.0 points. |
| Review the project against the assignment and prepare a README before peer testing. | The README documents setup, scoring, observed tests, limitations, and a separate peer-feedback record. | The run commands, button names, budget boundary, and invalid-input behavior were checked against the current project. |

The tie investigation showed why the sample data matters. Both rentals have a 15-minute commute and the same amenities, so increasing those weights cannot show which property is better on those features. Testing two fields where the listings favor opposite choices made it possible to predict the winner before running the program.
