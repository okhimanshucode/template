import uuid
import json
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta, timezone
from core.sql_connection import select_query, insert_query, update_query, delete_query, bulk_insert_query
from core.audit_decorator import audit_employee, extract_first_arg_as_entity_id, extract_result_id, extract_employee_id_from_kwargs
from auth.utils import hash_password
from audit.services import log_audit_trail

def _none_if_blank(v):
    return None if (v is None or (isinstance(v, str) and v.strip() == "")) else v

def _coerce_uuid_or_none(v: Any) -> Optional[str]:
    v = _none_if_blank(v)
    if v is None:
        return None
    return str(uuid.UUID(str(v)))  # raises if invalid

def _coerce_uuid_list(vals: Any) -> List[str]:
    if vals is None:
        return []
    if isinstance(vals, (str, uuid.UUID)):
        vals = [vals]
    out, seen = [], set()
    for v in vals:
        v = _none_if_blank(v)
        if not v:
            continue
        s = str(uuid.UUID(str(v)))  # raises if invalid
        if s not in seen:
            seen.add(s)
            out.append(s)
    return out

def _coerce_text_list(v: Any) -> Optional[List[str]]:
    """Accept None / "" / "a,b" / ["a","b"] -> clean list or None."""
    if v is None:
        return None
    if isinstance(v, list):
        items = [s.strip() for s in v if isinstance(s, str) and s.strip()]
        return items or None
    if isinstance(v, str):
        s = v.strip()
        if not s:
            return None
        parts = [p.strip() for p in s.split(",")] if "," in s else [s]
        parts = [p for p in parts if p]
        return parts or None
    return None

def fetch_employee_by_email(email: str):
    """Fetch employee from database"""
    try:
        sql = "SELECT * FROM employees WHERE email_address = %s"
        results = select_query(sql, (email,))
        if results:
            return results[0]
        return None
    except Exception as e:
        print(f"Database error: {e}")
        return None

def get_all_employees() -> List[Dict[str, Any]]:
    """Get all employees with their roles"""
    try:
        sql = """
           SELECT
            e.*,
            rl.role_names,
            rl.role_ids,
            COALESCE(cjs.campaigns, '[]'::json) AS campaigns
            FROM public.employees e
            LEFT JOIN LATERAL (
            SELECT
                STRING_AGG(DISTINCT r.role_name, ', ') AS role_names,
                COALESCE(ARRAY_AGG(DISTINCT r.role_id) FILTER (WHERE r.role_id IS NOT NULL), '{}'::uuid[]) AS role_ids
            FROM public.user_roles ur
            LEFT JOIN public.roles r ON r.role_id = ur.role_id
            WHERE ur.user_id = e.id
            ) rl ON TRUE
            LEFT JOIN LATERAL (
            SELECT COALESCE(
                    json_agg(
                        json_build_object(
                        'campaign_id', c.campaign_id,
                        'campaign_name', c.campaign_name,
                        'client_name', c.client_name,
                        'description', c.description,
                        'status', c.status,
                        'budget', c.budget,
                        'goal', c.goal,
                        'start_date', c.start_date,
                        'end_date', c.end_date,
                        'created_by', c.created_by,
                        'updated_by', c.updated_by,
                        'created_at', c.created_at,
                        'updated_at', c.updated_at
                        )
                        ORDER BY c.created_at DESC
                    ),
                    '[]'::json
                    ) AS campaigns
            FROM public.campaign_agents ca
            JOIN public.campaigns c ON c.campaign_id = ca.campaign_id
            WHERE ca.agent_id = e.id
            ) cjs ON TRUE
            ORDER BY e.created_at DESC;

        """
        results = select_query(sql)
        
        # Convert PostgreSQL array format to Python list for each employee
        for employee in results:
            if employee.get('role_ids'):
                # PostgreSQL arrays come as strings like '{uuid1,uuid2}'
                # Remove curly braces and split by comma
                role_ids_str = str(employee['role_ids'])
                if role_ids_str.startswith('{') and role_ids_str.endswith('}'):
                    role_ids_str = role_ids_str[1:-1]  # Remove curly braces
                    if role_ids_str:  # Check if not empty
                        employee['role_ids'] = [role_id.strip() for role_id in role_ids_str.split(',') if role_id.strip()]
                    else:
                        employee['role_ids'] = []
                else:
                    employee['role_ids'] = []
            else:
                employee['role_ids'] = []
        
        return results
    except Exception as e:
        print(f"Error fetching employees: {e}")
        return []

def get_employee_by_id(employee_id: str) -> Optional[Dict[str, Any]]:
    """Get employee by ID"""
    try:
        print(f"Looking for employee with ID: {employee_id}")
        sql = "SELECT * FROM employees WHERE id = %s"
        print(f"Values: {employee_id}")
        results = select_query(sql, (employee_id,))
        print(f"Query results: {results}")
        if results:
            print(f"Found employee: {results[0].get('name', 'Unknown')}")
            return results[0]
        else:
            print("No employee found with this ID")
            return None
    except Exception as e:
        print(f"Error fetching employee: {e}")
        return None

def _coalesce_campaign_ids(payload: Dict[str, Any]) -> List[str]:
    # Merge single campaign_id into campaign_ids (strings are fine; DB expects uuid)
    ids = payload.pop("campaign_ids", []) or []
    single = payload.pop("campaign_id", None)
    if single:
        ids.append(str(single))
    # Drop any falsy/duplicate values
    seen, deduped = set(), []
    for cid in ids:
        if cid and cid not in seen:
            seen.add(cid)
            deduped.append(cid)
    return deduped

@audit_employee("CREATE", 
                get_entity_id=extract_result_id,
                get_new_value=lambda result, *args, **kwargs: {
                    "employee_name": result.get('name', 'Unknown'),
                    "email_address": result.get('email_address', 'No email'),
                    "designation": result.get('designation', 'No designation'),
                    "location": result.get('location', 'No location'),
                    "building_name": result.get('building_name', 'No building'),
                    "floor": result.get('floor', 'No floor'),
                    "lob": result.get('lob', 'No LOB'),
                    "workdays": result.get('workdays', 'No workdays'),
                    "effective_from": result.get('effective_from', 'No start date'),
                    "effective_to": result.get('effective_to', 'No end date'),
                    "external_employee_id": result.get('external_employee_id', 'No external ID'),
                    "roles_assigned": len(result.get('role_ids', [])),
                    "campaigns_assigned": len(result.get('campaigns', [])),
                    "created_at": result.get('created_at'),
                    "full_details": {k: v for k, v in result.items() if k != 'password'}  # Exclude password
                } if result else None,
                get_employee_id=extract_employee_id_from_kwargs)
def create_employee(employee_data: Dict[str, Any], logged_by_employee_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Create new employee and assign roles/campaigns if provided."""
    try:
        print(f"=== Starting employee creation for: {employee_data.get('name')} ===")
        
        # Check if employee with this email already exists
        existing_email = employee_data.get("email_address")
        if existing_email:
            check_sql = "SELECT id FROM employees WHERE email_address = %s"
            existing_result = select_query(check_sql, (existing_email,))
            if existing_result:
                print(f"Employee with email {existing_email} already exists")
                return {"error": f"Employee with email {existing_email} already exists", "code": "DUPLICATE_EMAIL"}
        
        new_employee_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)
        print(f"Generated new employee ID: {new_employee_id}")

        # Hash password if provided
        password = None
        if employee_data.get("password"):
            password = hash_password(employee_data["password"])
            print("Password hashed successfully")

        # Extract associations before insert
        role_ids: List[str] = _coerce_uuid_list(employee_data.pop("role_ids", None))
        campaign_ids: List[str] = _coalesce_campaign_ids(employee_data)
        
        # Default to Agent role if no roles specified
        if not role_ids:
            agent_role_id = get_agent_role_id()
            if agent_role_id:
                role_ids = [agent_role_id]
                print("No roles specified, defaulting to Agent role")
            else:
                print("Warning: Could not find Agent role, employee will be created without roles")
                role_ids = []
        
        print(f"Role IDs to assign: {role_ids}")
        print(f"Campaign IDs to assign: {campaign_ids}")

        # Normalize types / blanks
        workdays = _none_if_blank(employee_data.get("workdays"))  # Keep as simple string
        managers = _none_if_blank(employee_data.get("managers"))
        it_tags  = _none_if_blank(employee_data.get("it_tags"))

        effective_from: date = employee_data.get("effective_from") or datetime.today().date()
        effective_to = _none_if_blank(employee_data.get("effective_to"))
        
        print(f"Normalized values - workdays: {workdays}, managers: {managers}, it_tags: {it_tags}")

        # Insert employee
        sql = """
            INSERT INTO public.employees
                (id, name, email_address, location, password, building_name, designation,
                 floor, lob, workdays, managers, it_tags, effective_from, effective_to,
                 created_at, updated_at, external_employee_id)
            VALUES
                (%s, %s, %s, %s, %s, %s, %s,
                 %s, %s, %s, %s, %s, %s, %s,
                 %s, %s, %s)
            RETURNING *
        """
        values = (
            new_employee_id,
            _none_if_blank(employee_data.get("name")),
            _none_if_blank(employee_data.get("email_address")),
            _none_if_blank(employee_data.get("location")),
            password,
            _none_if_blank(employee_data.get("building_name")),
            _none_if_blank(employee_data.get("designation")),
            _none_if_blank(employee_data.get("floor")),
            _none_if_blank(employee_data.get("lob")),
            workdays,                      # expects text column
            managers,                      # expects text column
            it_tags,                       # expects text column
            effective_from,
            effective_to,
            now,
            now,
            _none_if_blank(employee_data.get("external_employee_id"))
        )
        

        
        results = insert_query(sql, values)
        print(f"Insert query result: {results}")
        
        if not results:
            print("Failed to insert employee into database")
            return {"error": "Failed to create employee in database", "code": "INSERT_FAILED"}
        
        print(f"Successfully created employee with ID: {new_employee_id}")

        # Assign roles (if any)
        print(f"Assigning {len(role_ids)} roles to employee {new_employee_id}")
        if not role_ids:
            print("No roles to assign")
        else:
            for role_id in role_ids:
                print(f"Assigning role {role_id} to employee {new_employee_id}")
                assign_role_sql = """
                    INSERT INTO public.user_roles (user_id, role_id)
                    VALUES (%s, %s)
                    ON CONFLICT (user_id, role_id) DO NOTHING
                """
                assign_role_values = (new_employee_id, role_id)
        
                result = insert_query(assign_role_sql, assign_role_values)
                if result:
                    print(f"Successfully assigned role {role_id} to employee {new_employee_id}")
                else:
                    print(f"Failed to assign role {role_id} to employee {new_employee_id}")
                    print("This might be due to duplicate role assignment or database error")

        # Assign campaigns (if any) via junction table
        print(f"Assigning {len(campaign_ids)} campaigns to employee {new_employee_id}")
        for campaign_id in campaign_ids:
            print(f"Assigning campaign {campaign_id} to employee {new_employee_id}")
            assign_campaign_sql = """
                INSERT INTO public.campaign_agents (campaign_id, agent_id, added_at, added_by)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (campaign_id, agent_id) DO NOTHING
            """
            assign_campaign_vals = (
                campaign_id,
                new_employee_id,
                now,
                _coerce_uuid_or_none(logged_by_employee_id),
            )
            
            result = insert_query(assign_campaign_sql, assign_campaign_vals)
            if result:
                print(f"Successfully assigned campaign {campaign_id} to employee {new_employee_id}")
            else:
                print(f"Failed to assign campaign {campaign_id} to employee {new_employee_id}")

        # Return the freshly created employee
        created_employee = get_employee_by_id(new_employee_id)
        print(f"Final created employee: {created_employee}")
        
        # Verify role assignment
        if role_ids:
            verify_roles_sql = "SELECT role_id FROM user_roles WHERE user_id = %s"
            verify_roles_result = select_query(verify_roles_sql, (new_employee_id,))
            if verify_roles_result:
                assigned_roles = [str(row['role_id']) for row in verify_roles_result]
                print(f"Verified roles assigned to employee {new_employee_id}: {assigned_roles}")
            else:
                print(f"Warning: No roles found for employee {new_employee_id} after creation")
        
        # Generate and send initial password via email
        try:
            if created_employee and created_employee.get('email_address'):
                print(f"Generating initial password for new employee: {created_employee.get('email_address')}")
                
                # Generate secure password
                from core.otp_utils import generate_secure_password
                initial_password = generate_secure_password(12)
                
                # Hash and store the password
                hashed_password = hash_password(initial_password)
                
                # Update employee with the new password
                update_sql = """
                    UPDATE employees 
                    SET password = %s, updated_at = %s 
                    WHERE id = %s
                """
                update_query(update_sql, (hashed_password, datetime.utcnow(), new_employee_id))
                
                # Send password email
                from core.email_utils import send_otp_email
                email_sent = send_otp_email(
                    recipient_email=created_employee.get('email_address'),
                    otp=initial_password,
                    employee_name=created_employee.get('name', 'User')
                )
                
                if email_sent:
                    print(f"Initial password sent successfully to {created_employee.get('email_address')}")
                    
                    # Log the password generation
                    from audit.services import log_audit_trail
                    log_audit_trail(
                        employee_id=logged_by_employee_id or "system",
                        action_type="initial_password_generated",
                        entity_type="employees",
                        entity_id=new_employee_id,
                        new_value=created_employee,
                        old_value=None
                    )
                else:
                    print(f"Warning: Failed to send initial password email to {created_employee.get('email_address')}")
            else:
                print("Warning: Could not generate initial password - missing email address")
        except Exception as e:
            print(f"Warning: Error generating initial password: {e}")
            # Don't fail the employee creation if password generation fails
        
        return created_employee

    except Exception as e:
        print(f"Error creating employee: {e}")
        import traceback
        traceback.print_exc()
        return None

def create_employees_bulk(employees_data: List[Dict[str, Any]], logged_by_employee_id: str = None):
    """
    Create multiple employees in bulk. If an employee already exists, they are ignored.
    Returns the full list of employees, including existing ones.
    """
    try:
        print(f"Starting bulk creation of {len(employees_data)} employees")
        
        emails = [emp.get("email_address") for emp in employees_data]
        if not emails:
            return {"error": "No employee data provided."}

        # Check for existing employees
        sql_check = "SELECT email_address FROM employees WHERE email_address = ANY(%s)"
        existing_emails_rows = select_query(sql_check, (emails,))
        existing_emails = {row['email_address'] for row in existing_emails_rows} if existing_emails_rows else set()
        
        print(f"Found {len(existing_emails)} existing employees: {existing_emails}")

        # Filter out employees that already exist
        new_employees_data = [emp for emp in employees_data if emp.get("email_address") not in existing_emails]
        
        print(f"Will create {len(new_employees_data)} new employees")

        if new_employees_data:
            # Create employees one by one to ensure proper role and campaign assignment
            created_employees = []
            for emp in new_employees_data:
                try:
                    print(f"Creating employee: {emp.get('name')} ({emp.get('email_address')})")
                    print(f"Original role_ids: {emp.get('role_ids')}")
                    
                    # Ensure default Agent role if no roles specified
                    if not emp.get('role_ids'):
                        agent_role_id = get_agent_role_id()
                        if agent_role_id:
                            emp['role_ids'] = [agent_role_id]
                            print(f"Setting default Agent role {agent_role_id} for {emp.get('name')}")
                        else:
                            print(f"Warning: Could not find Agent role for {emp.get('name')}")
                            emp['role_ids'] = []
                    else:
                        print(f"Employee {emp.get('name')} already has roles: {emp.get('role_ids')}")
                    
                    print(f"Final role_ids before creation: {emp.get('role_ids')}")
                    
                    # Create the employee using the single create function
                    new_employee = create_employee(emp, logged_by_employee_id)
                    
                    if new_employee and "error" not in new_employee:
                        created_employees.append(new_employee)
                        print(f"Successfully created employee: {new_employee.get('name')}")
                    else:
                        print(f"Failed to create employee {emp.get('name')}: {new_employee}")
                        
                except Exception as e:
                    print(f"Error creating employee {emp.get('name')}: {e}")
                    continue

            print(f"Successfully created {len(created_employees)} out of {len(new_employees_data)} employees")

        # Fetch all employees from the original request (both existing and newly created)
        all_employees_sql = "SELECT * FROM employees WHERE email_address = ANY(%s)"
        all_employees = select_query(all_employees_sql, (emails,))
        
        print(f"Total employees found: {len(all_employees)}")
        
        return {
            "employees": all_employees,
            "created_count": len(new_employees_data),
            "existing_count": len(existing_emails),
            "total_count": len(all_employees)
        }
            
    except Exception as e:
        print(f"Error creating employees in bulk: {e}")
        return {"error": f"An unexpected error occurred: {str(e)}"}

@audit_employee("UPDATE",
                get_entity_id=extract_first_arg_as_entity_id,
                get_old_value=lambda *args, **kwargs: {
                    "employee_name": get_employee_by_id(args[0]).get('name', 'Unknown') if get_employee_by_id(args[0]) else 'Unknown',
                    "email_address": get_employee_by_id(args[0]).get('email_address', 'No email') if get_employee_by_id(args[0]) else 'No email',
                    "designation": get_employee_by_id(args[0]).get('designation', 'No designation') if get_employee_by_id(args[0]) else 'No designation',
                    "location": get_employee_by_id(args[0]).get('location', 'No location') if get_employee_by_id(args[0]) else 'No location',
                    "roles": get_employee_by_id(args[0]).get('role_names', 'No roles') if get_employee_by_id(args[0]) else 'No roles',
                    "campaigns": len(get_employee_by_id(args[0]).get('campaigns', [])) if get_employee_by_id(args[0]) else 0,
                    "full_details": get_employee_by_id(args[0])
                } if get_employee_by_id(args[0]) else None,
                get_new_value=lambda result, *args, **kwargs: {
                    "employee_name": result.get('name', 'Unknown') if result else 'Unknown',
                    "email_address": result.get('email_address', 'No email') if result else 'No email',
                    "designation": result.get('designation', 'No designation') if result else 'No designation',
                    "location": result.get('location', 'No location') if result else 'No location',
                    "roles": result.get('role_names', 'No roles') if result else 'No roles',
                    "campaigns": len(result.get('campaigns', [])) if result else 0,
                    "updated_at": result.get('updated_at') if result else None,
                    "full_details": result
                } if result else None,
                get_employee_id=extract_employee_id_from_kwargs)
def update_employee(employee_id: str, updates: Dict[str, Any], logged_by_employee_id: str = None) -> Optional[Dict[str, Any]]:
    """Update employee with only provided fields (except id)."""
    try:
        if not updates:
            print("No fields to update.")
            return None

        # Remove id if passed (cannot update primary key)
        updates.pop("id", None)

        # Get old value if logging is needed
        old_value = get_employee_by_id(employee_id) if logged_by_employee_id else None
        
        # Initialize timestamp for role and campaign assignments
        now = datetime.now(timezone.utc)
        
        # Handle role_ids separately
        role_ids = updates.pop('role_ids', None)
        
        # Handle campaign_ids separately
        campaign_ids = updates.pop('campaign_ids', None)
        
        # Handle password update separately if provided
        password = None
        if updates.get('password'):
            password = hash_password(updates.get('password'))
            # Remove password from updates to avoid storing plain text
            updates.pop('password')
        
        # Clean up empty strings and convert them to None for proper handling
        cleaned_updates = {}
        for field, value in updates.items():
            if value == "" or value == "":  # Empty string
                cleaned_updates[field] = None
            elif value is not None:
                cleaned_updates[field] = value
        
        # Build dynamic SQL for updates
        set_clauses = []
        values = []
        
        # Add all non-None fields to the update
        for field, value in cleaned_updates.items():
            if value is not None:
                set_clauses.append(f"{field} = %s")
                values.append(value)
        
        # Add password if provided
        if password:
            set_clauses.append("password = %s")
            values.append(password)
        
        # Add updated_at timestamp
        set_clauses.append("updated_at = NOW()")
        
        # Add employee_id to values
        values.append(employee_id)
        
        # Update employee record if there are fields to update
        if set_clauses:
            sql = f"""
                UPDATE employees 
                SET {', '.join(set_clauses)}
                WHERE id = %s
                RETURNING *
            """
            
            results = update_query(sql, values)
            if not results:
                return None
        
        # Handle role updates if provided
        if role_ids is not None:
            # Only update roles if there's an actual change (not just an empty array)
            current_roles = set()
            if role_ids:
                current_roles = set(role_ids)
            
            # Get existing roles to compare
            existing_roles_sql = "SELECT role_id FROM user_roles WHERE user_id = %s"
            existing_roles_result = select_query(existing_roles_sql, (employee_id,))
            existing_roles = set(str(row['role_id']) for row in existing_roles_result) if existing_roles_result else set()
            
            # Only update if there's a change
            if current_roles != existing_roles:
                # Remove existing role assignments
                delete_roles_sql = "DELETE FROM user_roles WHERE user_id = %s"
                delete_query(delete_roles_sql, (employee_id,))
                
                # Assign new roles
                if role_ids:
                    for role_id in role_ids:
                        if role_id:  # Skip empty role_ids
                            assign_role_sql = """
                                INSERT INTO user_roles (user_id, role_id)
                                VALUES (%s, %s)
                            """
                            assign_role_values = (employee_id, role_id)
                            insert_query(assign_role_sql, assign_role_values)
        
        # Handle campaign updates if provided
        if campaign_ids is not None:
            # Only update campaigns if there's an actual change (not just an empty array)
            current_campaigns = set()
            if campaign_ids:
                current_campaigns = set(campaign_ids)
            
            # Get existing campaigns to compare
            existing_campaigns_sql = "SELECT campaign_id FROM campaign_agents WHERE agent_id = %s"
            existing_campaigns_result = select_query(existing_campaigns_sql, (employee_id,))
            existing_campaigns = set(str(row['campaign_id']) for row in existing_campaigns_result) if existing_campaigns_result else set()
            
            # Only update if there's a change
            if current_campaigns != existing_campaigns:
                # Remove existing campaign assignments
                delete_campaigns_sql = "DELETE FROM campaign_agents WHERE agent_id = %s"
                delete_query(delete_campaigns_sql, (employee_id,))

                # Assign new campaigns
                if campaign_ids:
                    for campaign_id in campaign_ids:
                        if campaign_id:  # Skip empty campaign_ids
                            assign_campaign_sql = """
                                INSERT INTO campaign_agents (campaign_id, agent_id, added_at, added_by)
                                VALUES (%s, %s, %s, %s)
                            """
                            assign_campaign_values = (campaign_id, employee_id, now, _coerce_uuid_or_none(logged_by_employee_id))
                            insert_query(assign_campaign_sql, assign_campaign_values)
        
        updated_employee = get_employee_by_id(employee_id)
        return updated_employee
    except Exception as e:
        print(f"Error updating employee: {e}")
        return None

def update_employee_password(employee_id: str, new_password: str, logged_by_employee_id: str = None) -> bool:
    """Update employee password"""
    try:
        # Hash the new password
        password = hash_password(new_password)
        
        sql = "UPDATE employees SET password = %s, updated_at = NOW() WHERE id = %s"
        values = (password, employee_id)
        
        results = update_query(sql, values)
        return results is not None
    except Exception as e:
        print(f"Error updating employee password: {e}")
        return False

@audit_employee("DELETE",
                get_entity_id=extract_first_arg_as_entity_id,
                get_old_value=lambda *args, **kwargs: {
                    "employee_name": get_employee_by_id(args[0]).get('name', 'Unknown') if get_employee_by_id(args[0]) else 'Unknown',
                    "email_address": get_employee_by_id(args[0]).get('email_address', 'No email') if get_employee_by_id(args[0]) else 'No email',
                    "designation": get_employee_by_id(args[0]).get('designation', 'No designation') if get_employee_by_id(args[0]) else 'No designation',
                    "location": get_employee_by_id(args[0]).get('location', 'No location') if get_employee_by_id(args[0]) else 'No location',
                    "roles": get_employee_by_id(args[0]).get('role_names', 'No roles') if get_employee_by_id(args[0]) else 'No roles',
                    "campaigns": len(get_employee_by_id(args[0]).get('campaigns', [])) if get_employee_by_id(args[0]) else 0,
                    "deleted_at": datetime.now(timezone.utc).isoformat(),
                    "full_details": get_employee_by_id(args[0])
                } if get_employee_by_id(args[0]) else None,
                get_employee_id=extract_employee_id_from_kwargs)
def delete_employee(employee_id: str, logged_by_employee_id: str = None) -> bool:
    """Delete employee"""
    try:
        # First check if employee exists
        existing_employee = get_employee_by_id(employee_id)
        if not existing_employee:
            print(f"Employee with ID {employee_id} not found")
            return False
        
        # Get the old value before deleting for audit logging
        old_value = existing_employee if logged_by_employee_id else None
        
        # Delete related records first to avoid foreign key constraint violations
        # Delete user_roles
        delete_roles_sql = "DELETE FROM user_roles WHERE user_id = %s"
        delete_query(delete_roles_sql, (employee_id,))
        
        # Delete campaign_agents
        delete_campaigns_sql = "DELETE FROM campaign_agents WHERE agent_id = %s"
        delete_query(delete_campaigns_sql, (employee_id,))
        
        # Delete employee_availability
        delete_availability_sql = "DELETE FROM employee_availability WHERE employee_id = %s"
        delete_query(delete_availability_sql, (employee_id,))
        
        # Delete employee_preferences
        delete_preferences_sql = "DELETE FROM employee_preferences WHERE employee_id = %s"
        delete_query(delete_preferences_sql, (employee_id,))
        
        # Now delete the employee
        sql = "DELETE FROM employees WHERE id = %s"
        success = delete_query(sql, (employee_id,))
        
        # Log the activity if logged_by_employee_id is provided
        if success and logged_by_employee_id and old_value:
            log_audit_trail(
                employee_id=logged_by_employee_id,
                action_type="DELETE",
                entity_type="employees",
                entity_id=employee_id,
                old_value=old_value
            )
        
        if success:
            print(f"Successfully deleted employee with ID: {employee_id}")
        else:
            print(f"Failed to delete employee with ID: {employee_id}")
            
        return success
    except Exception as e:
        print(f"Error deleting employee: {e}")
        return False

def get_employee_availability(employee_id: uuid.UUID) -> List[Dict[str, Any]]:
    """Get employee availability"""
    try:
        sql = "SELECT * FROM employee_availability WHERE employee_id = %s"
        results = select_query(sql, (str(employee_id),))
        return results
    except Exception as e:
        print(f"Error fetching employee availability: {e}")
        return []

@audit_employee("UPDATE",
                get_entity_id=lambda *args, **kwargs: str(args[1]) if len(args) > 1 else None,
                get_old_value=lambda *args, **kwargs: get_employee_by_id(str(args[1])) if len(args) > 1 else None,
                get_new_value=lambda result, *args, **kwargs: result,
                get_employee_id=extract_employee_id_from_kwargs)
def update_employee_availability(availability_data: Dict[str, Any], employee_id: uuid.UUID, logged_by_employee_id: str = None) -> Dict[str, Any]:
    """Update employee availability"""
    print(availability_data)
    try:
        sql = """
            INSERT INTO employee_availability (employee_id, day_of_week, start_time, end_time, is_available, updated_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON CONFLICT (employee_id, day_of_week) 
            DO UPDATE SET 
                start_time = EXCLUDED.start_time,
                end_time = EXCLUDED.end_time,
                is_available = EXCLUDED.is_available,
                updated_at = NOW()
        """
        values = (
            str(employee_id),
            availability_data.get('day_of_week'),
            availability_data.get('start_time'),
            availability_data.get('end_time'),
            availability_data.get('is_available', True)
        )
        
        success = insert_query(sql, values)
        
        if success:
            fetch_sql = "SELECT * FROM employee_availability WHERE employee_id = %s AND day_of_week = %s"
            fetch_values = (str(employee_id), availability_data.get('day_of_week'))
            updated_record = select_query(fetch_sql, fetch_values)

            if updated_record:
                record = dict(updated_record[0])
                # Convert time objects to ISO 8601 string format
                if 'start_time' in record and hasattr(record['start_time'], 'isoformat'):
                    record['start_time'] = record['start_time'].isoformat()
                if 'end_time' in record and hasattr(record['end_time'], 'isoformat'):
                    record['end_time'] = record['end_time'].isoformat()
                return record
            
        return None
    except Exception as e:
        print(f"Error updating employee availability: {e}")
        return None

def get_employee_preferences(employee_id: uuid.UUID) -> Dict[str, Any]:
    """Get employee preferences"""
    try:
        sql = "SELECT * FROM employee_preferences WHERE employee_id = %s"
        results = select_query(sql, (str(employee_id),))
        return results[0] if results else None
    except Exception as e:
        print(f"Error fetching employee preferences: {e}")
        return None

@audit_employee("UPDATE",
                get_entity_id=lambda *args, **kwargs: str(args[1]) if len(args) > 1 else None,
                get_old_value=lambda *args, **kwargs: get_employee_by_id(str(args[1])) if len(args) > 1 else None,
                get_new_value=lambda result, *args, **kwargs: result,
                get_employee_id=extract_employee_id_from_kwargs)
def update_employee_preferences(preferences_data: Dict[str, Any], employee_id: uuid.UUID, logged_by_employee_id: str = None) -> Dict[str, Any]:
    """Update employee preferences"""
    try:
        sql = """
            INSERT INTO employee_preferences (employee_id, preferred_shifts, preferred_days, max_hours_per_week, updated_at)
            VALUES (%s, %s, %s, %s, NOW())
            ON CONFLICT (employee_id) 
            DO UPDATE SET 
                preferred_shifts = EXCLUDED.preferred_shifts,
                preferred_days = EXCLUDED.preferred_days,
                max_hours_per_week = EXCLUDED.max_hours_per_week,
                updated_at = NOW()
            RETURNING *
        """
        values = (
            str(employee_id),
            json.dumps(preferences_data.get('preferred_shifts')),
            json.dumps(preferences_data.get('preferred_days')),
            preferences_data.get('max_hours_per_week', 40)
        )
        success = insert_query(sql, values)
        if success:
            # After a successful update, fetch the latest preferences
            return get_employee_preferences(employee_id)
        
        return None
    except Exception as e:
        print(f"Error updating employee preferences: {e}")
        return None

def get_employees_by_department(department: str) -> List[Dict[str, Any]]:
    """Get employees by department"""
    try:
        sql = "SELECT * FROM employees WHERE department = %s ORDER BY name"
        results = select_query(sql, (department,))
        return results
    except Exception as e:
        print(f"Error fetching employees by department: {e}")
        return []

def get_all_roles() -> List[Dict[str, Any]]:
    """Get all available roles from the database"""
    try:
        sql = "SELECT role_id, role_name, description FROM roles ORDER BY role_name"
        results = select_query(sql)
        return results
    except Exception as e:
        print(f"Error fetching roles: {e}")
        return []

def get_agent_role_id() -> Optional[str]:
    """Get the Agent role ID from the database"""
    try:
        sql = "SELECT role_id FROM roles WHERE role_name = 'Agent' LIMIT 1"
        results = select_query(sql)
        if results:
            return str(results[0]['role_id'])
        else:
            print("Warning: Agent role not found in database")
            return None
    except Exception as e:
        print(f"Error fetching Agent role ID: {e}")
        return None

def get_employees_by_role(role_name: str) -> List[Dict[str, Any]]:
    """Get employees by role name"""
    try:
        sql = """
            SELECT DISTINCT e.*
            FROM employees e
            JOIN user_roles ur ON e.id = ur.user_id
            JOIN roles r ON ur.role_id = r.role_id
            WHERE r.role_name = %s
            ORDER BY e.name
        """
        results = select_query(sql, (role_name,))
        return results
    except Exception as e:
        print(f"Error fetching employees by role: {e}")
        return []

def search_employees(search_term: str) -> List[Dict[str, Any]]:
    """Search employees by name or email"""
    try:
        sql = """
            SELECT * FROM employees 
            WHERE name ILIKE %s OR email_address ILIKE %s 
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        results = select_query(sql, (search_pattern, search_pattern))
        return results
    except Exception as e:
        print(f"Error searching employees: {e}")
        return []

def get_employees_summary() -> Dict[str, Any]:
    """Get employees summary statistics"""
    try:
        # Total employees
        total_sql = "SELECT COUNT(*) as total FROM employees"
        total_results = select_query(total_sql)
        total = total_results[0]['total'] if total_results else 0
        
        # Employees by department
        dept_sql = """
            SELECT department, COUNT(*) as count
            FROM employees 
            GROUP BY department
            ORDER BY count DESC
        """
        dept_results = select_query(dept_sql)
        departments = {row['department']: row['count'] for row in dept_results}
        
        # Employees by role
        role_sql = """
            SELECT role, COUNT(*) as count
            FROM employees 
            GROUP BY role
            ORDER BY count DESC
        """
        role_results = select_query(role_sql)
        roles = {row['role']: row['count'] for row in role_results}
        
        return {
            'total_employees': total,
            'by_department': departments,
            'by_role': roles
        }
    except Exception as e:
        print(f"Error fetching employees summary: {e}")
        return {}

# Password Management Functions
def initiate_forgot_password(email_address: str) -> Dict[str, Any]:
    """
    Initiate forgot password process by generating and sending new password
    
    Args:
        email_address (str): Employee's email address
        
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Check if employee exists
        employee = fetch_employee_by_email(email_address)
        print(f"Employee: {employee}")
        if not employee:
            return {
                "status": "error",
                "code": 404,
                "message": "Employee not found with this email address"
            }
        
        # Generate secure password
        from core.otp_utils import generate_secure_password
        new_password = generate_secure_password(12)
        
        # Hash and store the new password
        hashed_password = hash_password(new_password)
        
        # Update employee password with new password
        update_sql = """
            UPDATE employees 
            SET password = %s, updated_at = %s 
            WHERE email_address = %s
        """
        update_query(update_sql, (hashed_password, datetime.utcnow(), email_address))
        
        # Send new password email
        from core.email_utils import send_password_reset_email
        email_sent = send_password_reset_email(
            recipient_email=email_address,
            otp=new_password,  # Using the otp parameter for the new password
            employee_name=employee.get('name', 'User')
        )
        
        if not email_sent:
            return {
                "status": "error",
                "code": 500,
                "message": "Failed to send password email. Please try again later."
            }
        
        # Log the password reset
        from audit.services import log_audit_trail
        log_audit_trail(
            entity_type="employee",
            entity_id=str(employee.get('id')),
            action_type="password_reset",
            employee_id=str(employee.get('id')),
            old_value=None,
            new_value={"password": "***HIDDEN***"}
        )
        
        return {
            "status": "success",
            "code": 200,
            "message": "New password has been sent to your email address",
            "data": {
                "email": email_address
            }
        }
        
    except Exception as e:
        print(f"Error in initiate_forgot_password: {e}")
        return {
            "status": "error",
            "code": 500,
            "message": "Internal server error. Please try again later."
        }

def verify_otp_and_reset_password(email_address: str, otp: str, new_password: str) -> Dict[str, Any]:
    """
    Verify OTP and reset password
    
    Args:
        email_address (str): Employee's email address
        otp (str): One-time password
        new_password (str): New password
        
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Check if employee exists
        employee = fetch_employee_by_email(email_address)
        if not employee:
            return {
                "status": "error",
                "code": 404,
                "message": "Employee not found with this email address"
            }
        
        # Verify OTP format
        from core.otp_utils import validate_otp_format
        if not validate_otp_format(otp):
            return {
                "status": "error",
                "code": 400,
                "message": "Invalid OTP format"
            }
        
        # Verify OTP against stored password
        from auth.utils import verify_password
        if not verify_password(otp, employee.get('password', '')):
            return {
                "status": "error",
                "code": 400,
                "message": "Invalid OTP"
            }
        
        # Check if OTP is expired
        from core.otp_utils import is_otp_expired
        if is_otp_expired(employee.get('updated_at', datetime.utcnow())):
            return {
                "status": "error",
                "code": 400,
                "message": "OTP has expired. Please request a new one."
            }
        
        # Validate new password strength
        from auth.utils import is_password_strong
        is_strong, issues = is_password_strong(new_password)
        if not is_strong:
            return {
                "status": "error",
                "code": 400,
                "message": "Password does not meet security requirements",
                "data": {"issues": issues}
            }
        
        # Hash and store new password
        hashed_password = hash_password(new_password)
        
        # Update employee password
        update_sql = """
            UPDATE employees 
            SET password = %s, updated_at = %s 
            WHERE email_address = %s
        """
        update_query(update_sql, (hashed_password, datetime.utcnow(), email_address))
        
        # Log the password change
        from audit.services import log_audit_trail
        log_audit_trail(
            entity_type="employee",
            entity_id=str(employee.get('id')),
            action="password_reset",
            details=f"Password reset via OTP for email: {email_address}",
            performed_by="system"
        )
        
        return {
            "status": "success",
            "code": 200,
            "message": "Password has been reset successfully"
        }
        
    except Exception as e:
        print(f"Error in verify_otp_and_reset_password: {e}")
        return {
            "status": "error",
            "code": 500,
            "message": "Internal server error. Please try again later."
        }

def change_password(employee_id: str, current_password: str, new_password: str) -> Dict[str, Any]:
    """
    Change employee password
    
    Args:
        employee_id (str): Employee ID
        current_password (str): Current password
        new_password (str): New password
        
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Fetch employee
        sql = "SELECT * FROM employees WHERE id = %s"
        results = select_query(sql, (employee_id,))
        if not results:
            return {
                "status": "error",
                "code": 404,
                "message": "Employee not found"
            }
        
        employee = results[0]
        
        # Verify current password
        from auth.utils import verify_password
        if not verify_password(current_password, employee.get('password', '')):
            return {
                "status": "error",
                "code": 400,
                "message": "Current password is incorrect"
            }
        
        # Validate new password strength
        from auth.utils import is_password_strong
        is_strong, issues = is_password_strong(new_password)
        if not is_strong:
            return {
                "status": "error",
                "code": 400,
                "message": "Password does not meet security requirements",
                "data": {"issues": issues}
            }
        
        # Hash and store new password
        hashed_password = hash_password(new_password)
        
        # Update employee password
        update_sql = """
            UPDATE employees 
            SET password = %s, updated_at = %s 
            WHERE id = %s
        """
        update_query(update_sql, (hashed_password, datetime.utcnow(), employee_id))

        # Log the password change
        from audit.services import log_audit_trail
        log_audit_trail(
            entity_type="employee",
            entity_id=employee_id,
            action_type="password_change",
            employee_id=employee_id,
           
            
        )
        
        return {
            "status": "success",
            "code": 200,
            "message": "Password has been changed successfully"
        }
        
    except Exception as e:
        print(f"Error in change_password: {e}")
        return {
            "status": "error",
            "code": 500,
            "message": "Internal server error. Please try again later."
        }

def verify_otp(email_address: str, otp: str) -> Dict[str, Any]:
    """
    Verify OTP without resetting password
    
    Args:
        email_address (str): Employee's email address
        otp (str): One-time password
        
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Check if employee exists
        employee = fetch_employee_by_email(email_address)
        if not employee:
            return {
                "status": "error",
                "code": 404,
                "message": "Employee not found with this email address"
            }
        
        # Verify OTP format
        from core.otp_utils import validate_otp_format
        if not validate_otp_format(otp):
            return {
                "status": "error",
                "code": 400,
                "message": "Invalid OTP format"
            }
        
        # Verify OTP against stored password
        from auth.utils import verify_password
        if not verify_password(otp, employee.get('password', '')):
            return {
                "status": "error",
                "code": 400,
                "message": "Invalid OTP",
                "is_valid": False
            }
        
        # Check if OTP is expired
        from core.otp_utils import is_otp_expired
        if is_otp_expired(employee.get('updated_at', datetime.utcnow())):
            return {
                "status": "error",
                "code": 400,
                "message": "OTP has expired",
                "is_valid": False
            }
        
        return {
            "status": "success",
            "code": 200,
            "message": "OTP is valid",
            "is_valid": True
        }
        
    except Exception as e:
        print(f"Error in verify_otp: {e}")
        return {
            "status": "error",
            "code": 500,
            "message": "Internal server error. Please try again later.",
            "is_valid": False
        }

def check_password_strength(password: str) -> Dict[str, Any]:
    """
    Check password strength and provide suggestions
    
    Args:
        password (str): Password to check
        
    Returns:
        Dict[str, Any]: Password strength analysis
    """
    try:
        from auth.utils import is_password_strong
        is_strong, issues = is_password_strong(password)
        
        suggestions = []
        if not is_strong:
            if len(password) < 8:
                suggestions.append("Make your password at least 8 characters long")
            if not any(c.isupper() for c in password):
                suggestions.append("Include at least one uppercase letter")
            if not any(c.islower() for c in password):
                suggestions.append("Include at least one lowercase letter")
            if not any(c.isdigit() for c in password):
                suggestions.append("Include at least one number")
            if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
                suggestions.append("Include at least one special character")
        
        return {
            "status": "success",
            "code": 200,
            "is_strong": is_strong,
            "issues": issues,
            "suggestions": suggestions
        }
        
    except Exception as e:
        print(f"Error in check_password_strength: {e}")
        return {
            "status": "error",
            "code": 500,
            "message": "Internal server error. Please try again later.",
            "is_strong": False,
            "issues": [],
            "suggestions": []
        }

def generate_initial_password_for_employee(email_address: str) -> Dict[str, Any]:
    """
    Generate initial password for new employee and send via email
    
    Args:
        email_address (str): Employee's email address
        
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Check if employee exists
        employee = fetch_employee_by_email(email_address)
        if not employee:
            return {
                "status": "error",
                "code": 404,
                "message": "Employee not found with this email address"
            }
        
        # Generate secure password
        from core.otp_utils import generate_secure_password
        initial_password = generate_secure_password(12)
        
        # Hash and store password
        hashed_password = hash_password(initial_password)
        
        # Update employee password
        update_sql = """
            UPDATE employees 
            SET password = %s, updated_at = %s 
            WHERE email_address = %s
        """
        update_query(update_sql, (hashed_password, datetime.utcnow(), email_address))
        
        # Send password email
        from core.email_utils import send_otp_email
        email_sent = send_otp_email(
            recipient_email=email_address,
            otp=initial_password,
            employee_name=employee.get('name', 'User')
        )
        
        if not email_sent:
            return {
                "status": "error",
                "code": 500,
                "message": "Failed to send password email. Please try again later."
            }
        
        # Log the password generation
        from audit.services import log_audit_trail
        log_audit_trail(
            entity_type="employee",
            entity_id=str(employee.get('id')),
            action="initial_password_generated",
            details=f"Initial password generated and sent to email: {email_address}",
            performed_by="system"
        )
        
        return {
            "status": "success",
            "code": 200,
            "message": "Initial password has been generated and sent to your email",
            "data": {
                "email": email_address
            }
        }
        
    except Exception as e:
        print(f"Error in generate_initial_password_for_employee: {e}")
        return {
            "status": "error",
            "code": 500,
            "message": "Internal server error. Please try again later."
        }
